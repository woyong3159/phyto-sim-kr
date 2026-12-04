"""score.py 검증 테스트. 가짜 예시 데이터(tests/fixtures)만 쓴다. 실제 data/와 섞지 않는다.

실행: python3 -m unittest discover -s .claude/skills/stay-evaluator/tests -v
"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(SKILL / "scripts"))

import yaml  # noqa: E402

import score  # noqa: E402

CFG = yaml.safe_load((SKILL / "config.yaml").read_text(encoding="utf-8"))
FX = score.FX(CFG)
SEG_A = next(s for s in CFG["segments"] if s["id"] == "A")  # 2박, 도시
SEG_B = next(s for s in CFG["segments"] if s["id"] == "B")  # 2박, 렌터카


def opt(name, bed_text, per_night_krw, basis="dated", **kw):
    o = {"name": name, "bed_text": bed_text,
         "price": {"amount": per_night_krw * 2, "currency": "KRW", "per": "stay", "basis": basis,
                   "taxes_included": True, "checked_at": "2026-12-04", "source": "example"}}
    o.update(kw)
    return o


def cand(cid="X", options=None, **kw):
    c = {"id": cid, "name": f"예시 숙소 {cid}", "is_example": True, "area": "Taksim", "type": "hotel",
         "availability": {"status": "available"},
         "ratings": [{"platform": "example", "score": 9.0, "scale": 10, "count": 500,
                      "categories": {"cleanliness": 9.1, "location": 9.3, "service": 9.0}}],
         "options": options or [], "facts": {}, "mentions": {}}
    c.update(kw)
    return c


def full_facts(c):
    """근거 충족률을 높이기 위해 모든 지표에 근거를 채운 예시."""
    c = copy.deepcopy(c)
    c["facts"].update({"extra_costs_known": True, "extra_cost_krw_total": 0, "private_bathroom": True,
                       "transit_walk_min": 5, "airport_min": 60, "airport_mode": "지하철", "late_checkin": "24h",
                       "luggage_storage": True, "elevator": True,
                       "parking": {"type": "free_onsite", "walk_m": 0, "fee_krw_per_night": 0,
                                   "reservation": "not_needed", "winter_access": "easy"},
                       "key_spot_m": 300, "balloon_pickup": True})
    for ind in score.INDICATORS:
        if score.INDICATORS[ind]["method"] == "mentions":
            c["mentions"][ind] = {"pos": 3, "neg": 0}
    for o in c["options"]:
        o.setdefault("cancel_free_until", "2026-12-19")
    return c


def ev(c, seg=SEG_A, prior=8.3):
    return score.evaluate(c, seg, CFG, FX, prior)


class BedTextTests(unittest.TestCase):
    def test_classify(self):
        cases = {
            "2 single beds": "two_beds",
            "1 double bed and 1 single bed": "two_beds",
            "2 twin beds": "two_beds",
            "1 large double bed": "one_bed",
            "1 Queen bed": "one_bed",
            "1 double bed or 2 single beds": "needs_check",
            "2 single beds or 1 double bed": "needs_check",
            "Double or Twin": "needs_check",
            "Twin beds on request": "needs_check",
            "1 double bed + 1 sofa bed": "one_bed",
            "": "unknown",
            None: "unknown",
            "싱글 침대 2개": "two_beds",
        }
        for text, want in cases.items():
            with self.subTest(text=text):
                self.assertEqual(score.classify_bed_text(text)["class"], want)

    def test_sofa_not_counted(self):
        r = score.classify_bed_text("1 double bed + 1 sofa bed")
        self.assertEqual(r["beds"], 1)
        self.assertTrue(r["sofa"])


class BedRuleBoundaryTests(unittest.TestCase):
    """차액 경계값: 5만(포함 → 트윈), 10만(포함 → 더블 가능)."""

    def test_boundaries(self):
        rule = CFG["bed_rule"]
        self.assertEqual(score.bed_decision(0, rule), "twin")
        self.assertEqual(score.bed_decision(50000, rule), "twin")
        self.assertEqual(score.bed_decision(50001, rule), "user_choice")
        self.assertEqual(score.bed_decision(99999, rule), "user_choice")
        self.assertEqual(score.bed_decision(100000, rule), "double_ok")
        self.assertEqual(score.bed_decision(-20000, rule), "twin")
        self.assertEqual(score.bed_decision(None, rule), "no_compare")

    def test_twin_over_budget_small_diff_eliminated(self):
        # 트윈 18만, 더블 13만 → 차액 5만 → 트윈 선택 → 예산 초과 탈락
        e = ev(cand(options=[opt("T", "2 single beds", 180000), opt("D", "1 double bed", 130000)]))
        self.assertEqual(e["bed"]["diff_per_night_krw"], 50000)
        self.assertEqual(e["bed"]["decision"], "twin")
        self.assertEqual(e["status"], "eliminated")

    def test_user_choice_band_uses_double_when_twin_over(self):
        # 트윈 20만, 더블 13만 → 차액 7만 → 사용자 결정, 더블 기준 통과
        e = ev(cand(options=[opt("T", "2 single beds", 200000), opt("D", "1 double bed", 130000)]))
        self.assertEqual(e["bed"]["decision"], "user_choice")
        self.assertEqual(e["bed"]["basis"], "double")
        self.assertEqual(e["status"], "regular")
        self.assertTrue(any("사용자 결정" in w for w in e["warnings"]))

    def test_double_ok_at_exactly_100k(self):
        e = ev(cand(options=[opt("T", "2 single beds", 240000), opt("D", "1 double bed", 140000)]))
        self.assertEqual(e["bed"]["diff_per_night_krw"], 100000)
        self.assertEqual(e["bed"]["decision"], "double_ok")
        self.assertEqual(e["bed"]["basis"], "double")
        self.assertEqual(e["status"], "regular")

    def test_twin_kept_when_within_budget(self):
        e = ev(cand(options=[opt("T", "2 single beds", 140000), opt("D", "1 double bed", 30000)]))
        self.assertEqual(e["bed"]["decision"], "double_ok")
        self.assertEqual(e["bed"]["basis"], "twin")

    def test_needs_check_flagged(self):
        e = ev(cand(options=[opt("T", "1 double bed or 2 single beds", 120000)]))
        self.assertEqual(e["bed"]["basis"], "twin")
        self.assertIn("beds", e["inquiry_needed"])
        self.assertTrue(any("확인 필요" in w for w in e["warnings"]))


class BudgetBoundaryTests(unittest.TestCase):
    """예산 경계값: 15만(포함 통과), 50만(특별 예외 포함 통과)."""

    def test_cap_150k(self):
        self.assertEqual(ev(cand(options=[opt("T", "2 single beds", 150000)]))["status"], "regular")
        self.assertEqual(ev(cand(options=[opt("T", "2 single beds", 150001)]))["status"], "eliminated")

    def test_special_500k(self):
        sp = {"type": "cave_room", "description": "암반 동굴 객실", "evidence": ["후기: 진짜 동굴 객실"]}
        self.assertEqual(ev(cand(options=[opt("T", "2 single beds", 150001)], special=sp))["status"], "special")
        self.assertEqual(ev(cand(options=[opt("T", "2 single beds", 500000)], special=sp))["status"], "special")
        self.assertEqual(ev(cand(options=[opt("T", "2 single beds", 500001)], special=sp))["status"], "eliminated")

    def test_view_is_not_special(self):
        sp = {"type": "view", "description": "보스포루스 뷰", "evidence": ["뷰 좋음"]}
        e = ev(cand(options=[opt("T", "2 single beds", 200000)], special=sp))
        self.assertEqual(e["status"], "eliminated")

    def test_special_without_evidence_rejected(self):
        sp = {"type": "hamam", "description": "하맘", "evidence": []}
        self.assertEqual(ev(cand(options=[opt("T", "2 single beds", 200000)], special=sp))["status"], "eliminated")

    def test_foreign_currency_and_rounding(self):
        # 2박 총액 10,000 TRY → 원화 환산 후 1박
        o = {"name": "T", "bed_text": "2 single beds",
             "price": {"amount": 10000, "currency": "TRY", "per": "stay", "basis": "dated"}}
        e = ev(cand(options=[o]))
        want = score.krw_round(10000 * CFG["fx"]["to_krw"]["TRY"] / 2)
        self.assertEqual(e["chosen"]["price"]["per_night_krw"], want)

    def test_reference_price_flagged(self):
        e = ev(cand(options=[opt("T", "2 single beds", 90000, basis="reference")]))
        self.assertEqual(e["status"], "regular")
        self.assertTrue(any("참고 가격" in w for w in e["warnings"]))


class FilterTests(unittest.TestCase):
    def test_red_flag_repeat(self):
        o = [opt("T", "2 single beds", 100000)]
        e1 = ev(cand(options=o, red_flags=[{"type": "bedbugs_insects", "recent_count": 1}]))
        e2 = ev(cand(options=o, red_flags=[{"type": "bedbugs_insects", "recent_count": 2}]))
        self.assertEqual(e1["status"], "regular")
        self.assertEqual(e2["status"], "eliminated")

    def test_sold_out(self):
        e = ev(cand(options=[opt("T", "2 single beds", 100000)], availability={"status": "sold_out"}))
        self.assertEqual(e["status"], "eliminated")

    def test_car_segment_needs_parking(self):
        c = cand(options=[opt("T", "2 single beds", 100000)])
        c["facts"]["parking"] = {"type": "none"}
        self.assertEqual(ev(c, SEG_B)["status"], "eliminated")
        c["facts"]["parking"] = {"type": "free_onsite"}
        self.assertEqual(ev(c, SEG_B)["status"], "regular")
        # 도시 구간에서는 주차 없음이 탈락 사유가 아니다
        c["facts"]["parking"] = {"type": "none"}
        self.assertEqual(ev(c, SEG_A)["status"], "regular")


class MathTests(unittest.TestCase):
    def test_bayes(self):
        self.assertAlmostEqual(score.bayes_mean(10.0, 0, 8.0, 50), 8.0)
        self.assertAlmostEqual(score.bayes_mean(10.0, 50, 8.0, 50), 9.0)
        self.assertGreater(score.bayes_mean(9.0, 100000, 8.0, 50), 8.99)

    def test_few_reviews_shrink(self):
        few = cand(ratings=[{"platform": "x", "score": 9.9, "count": 5}])
        many = cand(ratings=[{"platform": "x", "score": 9.3, "count": 2000}])
        rf = score.combined_rating(few, 8.3, 50)
        rm = score.combined_rating(many, 8.3, 50)
        self.assertLess(rf["adj10"], rm["adj10"])  # 후기 5건의 9.9는 후기 2000건의 9.3보다 낮게 본다

    def test_mentions(self):
        self.assertEqual(score.mention_to_5(0, 0), 2.5)
        self.assertGreater(score.mention_to_5(10, 0), 4.5)
        self.assertLess(score.mention_to_5(0, 4), 1.0)

    def test_weights_sum_100(self):
        for prof, w in CFG["weights"].items():
            self.assertEqual(sum(w.values()), 100, prof)

    def test_max_score_is_100(self):
        c = full_facts(cand(options=[opt("T", "2 single beds", 40000)],
                            ratings=[{"platform": "x", "score": 10, "count": 100000,
                                      "categories": {"cleanliness": 10, "location": 10, "service": 10}}]))
        for ind in c["mentions"]:
            c["mentions"][ind] = {"pos": 100000, "neg": 0}
        c["facts"]["airport_min"] = 20
        c["facts"]["key_spot_m"] = 50
        c["analyst"] = {"noise.nye": {"score": 5, "reason": "예시"}}
        c["options"][0]["cancel_free_until"] = "2026-12-01"
        e = ev(c)
        self.assertLessEqual(e["total"], 100.0)
        self.assertGreater(e["total"], 99.0)


class CoverageAndRankingTests(unittest.TestCase):
    def test_low_coverage_excluded_from_picks(self):
        good = full_facts(cand("G", options=[opt("T", "2 single beds", 120000)]))
        thin = cand("THIN", options=[opt("T", "2 single beds", 60000)])  # 근거 거의 없음
        thin["ratings"] = []
        evs = [ev(good), ev(thin)]
        self.assertLess(evs[1]["coverage_pct"], 60)
        rk = score.rank_segment(evs, SEG_A, CFG)
        self.assertEqual([p["id"] for p in rk["picks"]], ["G"])
        self.assertIn("THIN", rk["low_coverage"])
        self.assertTrue(rk["relax"])  # 2곳을 못 채우면 완화 제안

    def test_second_pick_differs(self):
        a = full_facts(cand("A1", options=[opt("T", "2 single beds", 140000)]))
        b = full_facts(cand("A2", options=[opt("T", "2 single beds", 139000)]))  # 같은 성격·비슷한 가격
        c = full_facts(cand("A3", options=[opt("T", "2 single beds", 80000)], area="Sultanahmet"))
        c["mentions"]["clean.room"] = {"pos": 0, "neg": 3}
        evs = [ev(a), ev(b), ev(c)]
        rk = score.rank_segment(evs, SEG_A, CFG)
        self.assertEqual(rk["picks"][0]["id"], max(evs, key=lambda e: e["total"])["id"])
        self.assertEqual(len(rk["picks"]), 2)
        second = rk["picks"][1]["id"]
        first = rk["picks"][0]["id"]
        self.assertNotEqual(second, first)
        if {first, second} != {"A1", "A2"}:
            self.assertIn("A3", (first, second))

    def test_one_bed_only_cross_rule(self):
        tw = full_facts(cand("TW", options=[opt("T", "2 single beds", 130000)]))
        db = full_facts(cand("DB", options=[opt("D", "1 double bed", 90000)]))  # 차액 4만 → 트윈 우선
        evs = [ev(tw), ev(db)]
        score.rank_segment(evs, SEG_A, CFG)
        self.assertEqual(evs[1]["status"], "eliminated")
        db2 = full_facts(cand("DB2", options=[opt("D", "1 double bed", 30000)]))  # 차액 10만 → 허용
        evs = [ev(tw), ev(db2)]
        score.rank_segment(evs, SEG_A, CFG)
        self.assertEqual(evs[1]["status"], "regular")


class EndToEndTests(unittest.TestCase):
    def test_fixture_run_and_example_guard(self):
        fx_dir = HERE / "fixtures" / "example-trip"
        with tempfile.TemporaryDirectory() as tmp:
            res = score.run(CFG, fx_dir, Path(tmp), only="A", allow_examples=True, now="2026-12-04 00:00")
            report = (Path(tmp) / "report.md").read_text(encoding="utf-8")
            self.assertIn("구간 A", report)
            picks = res["segments"]["A"]["ranking"]["picks"]
            self.assertEqual(picks[0]["id"], "ex-a-good")
            ids = {e["id"]: e for e in res["segments"]["A"]["evaluations"]}
            self.assertEqual(ids["ex-a-over"]["status"], "eliminated")
            self.assertEqual(ids["ex-a-special"]["status"], "special")
            # 같은 입력 → 같은 결과(결정론)
            res2 = score.run(CFG, fx_dir, None, only="A", allow_examples=True, now="2026-12-04 00:00")
            self.assertEqual(json.dumps(res, sort_keys=True), json.dumps(res2, sort_keys=True))
        with self.assertRaises(SystemExit):
            score.run(CFG, fx_dir, None, only="A", allow_examples=False)

    def test_real_data_has_no_examples(self):
        real = SKILL / "data"
        for p in real.rglob("*.json"):
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                self.assertFalse(data.get("is_example"), f"예시 데이터가 실제 폴더에 있음: {p}")


class NewRuleTests(unittest.TestCase):
    """추가 규칙: 휴업·인접 날짜 가격·무료 취소(마감일 미상)·트윈 객실 유형이 있는 더블 전용."""

    def test_closed_is_eliminated(self):
        c = full_facts(cand("CL", options=[opt("T", "2 single beds", 90000)]))
        c["availability"] = {"status": "closed", "note": "11/15~3/31 휴업"}
        e = ev(c)
        self.assertEqual(e["status"], "eliminated")
        self.assertTrue(any("영업 안 함" in r and "휴업" in r for r in e["eliminated_reasons"]))

    def test_neighbor_dated_label_and_budget_tag(self):
        c = full_facts(cand("NB", options=[opt("T", "2 single beds", 150001, basis="neighbor_dated")]))
        e = ev(c)
        self.assertEqual(e["status"], "eliminated")
        self.assertTrue(any("인접 날짜 가격 기준" in r for r in e["eliminated_reasons"]))
        ok = ev(full_facts(cand("NB2", options=[opt("T", "2 single beds", 150000, basis="neighbor_dated")])))
        self.assertNotEqual(ok["status"], "eliminated")
        self.assertTrue(any("인접 구간" in w for w in ok["warnings"]))
        self.assertIn("인접 날짜", score.BASIS_LABEL["neighbor_dated"])

    def test_free_cancel_without_deadline_is_partial(self):
        o = opt("T", "2 single beds", 100000, cancel_text="Free Cancellation")
        c = full_facts(cand("FC", options=[o]))
        c["options"][0].pop("cancel_free_until", None)
        self.assertTrue(score.free_cancel_no_deadline(c["options"][0]))
        ind = ev(c)["categories"]["cancel"]["indicators"]["cancel.deadline"]
        self.assertEqual(ind["score"], 3.0)
        self.assertEqual(ind["evidence"], 0.5)
        self.assertFalse(score.free_cancel_no_deadline({"cancel_text": "환불 불가"}))
        self.assertFalse(score.free_cancel_no_deadline(None))

    def test_double_only_with_twin_room_type_not_cross_eliminated(self):
        tw = full_facts(cand("TW", options=[opt("T", "2 single beds", 130000)]))
        db = full_facts(cand("DB", options=[opt("D", "1 double bed", 90000)]))  # 차액 4만 → 원래는 탈락
        db["room_types"] = [{"name": "Standard Twin", "bed_text": "2 single beds"}]
        evs = [ev(tw), ev(db)]
        score.rank_segment(evs, SEG_A, CFG)
        self.assertEqual(evs[1]["status"], "regular")
        self.assertTrue(any("트윈 객실 유형은 있으나" in w for w in evs[1]["warnings"]))

    def test_reference_uplift_median(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "A"
            d.mkdir()
            for i, (dated, ref) in enumerate([(120000, 100000), (150000, 100000), (300000, 100000)]):
                c = cand(f"U{i}", options=[opt("T", "2 single beds", dated),
                                           opt("R", None, ref, basis="reference")])
                c["links"] = {"trip": f"https://example.invalid/hotels/detail-{i}"}
                (d / f"U{i}.json").write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
            (d / "_longlist.json").write_text("[]", encoding="utf-8")  # '_' 파일은 후보가 아님
            up = score.reference_uplift(CFG, Path(tmp), FX, allow_examples=True)
            self.assertEqual(up["n"], 3)
            self.assertAlmostEqual(up["factor"], 1.5)
            self.assertEqual(len(score.load_candidates(Path(tmp), "A", True)), 3)
            few = dict(CFG, reference_price={"uplift": "auto", "min_pairs": 5, "fallback": 1.0})
            self.assertEqual(score.reference_uplift(few, Path(tmp), FX, True)["factor"], 1.0)
            fixed = dict(CFG, reference_price={"uplift": 1.3})
            self.assertEqual(score.reference_uplift(fixed, Path(tmp), FX, True)["factor"], 1.3)

    def test_reference_price_scored_with_uplift_but_budget_on_raw(self):
        cfg = dict(CFG, _uplift={"factor": 1.5})
        c = full_facts(cand("RF", options=[opt("R", None, 140000, basis="reference")]))
        e = score.evaluate(c, SEG_A, cfg, FX, 8.3)
        self.assertNotEqual(e["status"], "eliminated")  # 원가격 14만 ≤ 15만
        self.assertTrue(any("예산 초과 가능성" in w for w in e["warnings"]))  # 추정 21만
        self.assertIn("보정", e["categories"]["value"]["indicators"]["value.price_level"]["why"])

    def test_check_links_and_notes(self):
        e = {"name": "Hotel A & B", "links": {"trip": "https://www.trip.com/hotels/x-hotel-detail-123/y/"}}
        links = dict(score.check_links(e, SEG_A, CFG))
        self.assertIn("hotelId=123", links["Trip.com"])
        self.assertIn("checkIn=2026-12-26", links["Trip.com"])
        self.assertIn("Hotel+A+%26+B", links["Booking.com"])
        self.assertNotIn("Trip.com", dict(score.check_links({"name": "N", "links": {}}, SEG_A, CFG)))
        self.assertEqual(score._note_lines(["a", {"제목": "내용"}, None]), ["a", "제목: 내용"])
        self.assertEqual(score._cell("A | B"), "A · B")


class ReviewTextTests(unittest.TestCase):
    """후기 집계: 한국어 부정 표현, 후기 병합 중복 제거."""

    @classmethod
    def setUpClass(cls):
        import extract_tripcom
        import mentions
        cls.m = mentions
        cls.x = extract_tripcom

    def spec(self, ind):
        return self.m.KO["indicators"][ind]

    def test_korean_negation(self):
        sp = self.spec("clean.room")
        self.assertEqual(self.m.ko_classify_clause(sp, "방이 아주 깨끗했어요"), "pos")
        self.assertEqual(self.m.ko_classify_clause(sp, "방이 깨끗하지 않았어요"), "neg")
        self.assertIsNone(self.m.ko_classify_clause(sp, "조식이 맛있었어요"))

    def test_korean_clause_split(self):
        parts = self.m.ko_clauses("위치는 좋았지만 방이 더러웠어요")
        self.assertEqual(len(parts), 2)

    def test_review_text_prefers_english(self):
        self.assertEqual(self.m.review_text({"text": "x", "text_en": "clean", "text_ko": "깨끗"})[1], "en")
        self.assertEqual(self.m.review_text({"text": "깨끗", "lang": "ko"})[1], "ko")

    def test_merge_reviews_dedupe(self):
        ex = {"reviews": [{"date": "2026-11-01", "text": "Great  stay", "id": None}]}
        added = self.x.merge_reviews(ex, [{"date": "2026-11-01", "text": "Great stay", "id": 7, "text_ko": "좋음"},
                                          {"date": "2026-11-02", "text": "Other"}])
        self.assertEqual(added, 1)
        self.assertEqual(len(ex["reviews"]), 2)
        self.assertEqual(ex["reviews"][0]["id"], 7)
        self.assertEqual(ex["reviews"][0]["text_ko"], "좋음")


SEG_C = next(s for s in CFG["segments"] if s["id"] == "C")
SEG_D = next(s for s in CFG["segments"] if s["id"] == "D")


class SegmentRuleTests(unittest.TestCase):
    """2026-12-04 요청: B 동굴 가중치, C 스키 가중치, D 탁심 광장 제외, 예약 가능 확인만 추천."""

    def test_new_profiles_sum_100(self):
        for name in ("car_cave", "ski"):
            self.assertEqual(sum(CFG["weights"][name].values()), 100)
        self.assertEqual(SEG_B["profile"], "car_cave")
        self.assertEqual(SEG_C["profile"], "ski")

    def test_cave_option_preferred_and_scored(self):
        o1 = opt("Stone Twin", "2 single beds", 90000)
        o2 = opt("Cave Twin", "2 single beds", 120000, cave=True)
        c = full_facts(cand("CV", options=[o1, o2]))
        c["facts"]["cave"] = "genuine"
        e = ev(c, SEG_B)
        self.assertEqual(e["chosen"]["name"], "Cave Twin")  # 예산 안이면 동굴 객실을 고른다
        self.assertEqual(e["categories"]["cave"]["indicators"]["cave.bookable"]["score"], 5.0)
        self.assertEqual(e["categories"]["cave"]["indicators"]["cave.genuine"]["score"], 5.0)
        o3 = opt("Cave Twin", "2 single beds", 160000, cave=True)  # 동굴 객실이 예산 초과 → 일반 트윈
        c2 = full_facts(cand("CV2", options=[o1, o3]))
        e2 = ev(c2, SEG_B)
        self.assertEqual(e2["chosen"]["name"], "Stone Twin")
        self.assertEqual(e2["categories"]["cave"]["indicators"]["cave.bookable"]["evidence"], 0.0)

    def test_ski_segment_indicators(self):
        c = full_facts(cand("SK", options=[opt("T", "2 single beds", 100000)]))
        c["facts"].update({"ski_access": "walk", "ski_storage": True, "snow_access": "easy"})
        e = ev(c, SEG_C)
        self.assertIn("reviews", e["categories"])
        self.assertNotIn("value.quality", e["categories"]["value"]["indicators"])  # 이중 계산 방지
        self.assertEqual(e["categories"]["location"]["indicators"]["loc.ski_access"]["score"], 4.0)
        self.assertEqual(e["categories"]["amenities"]["indicators"]["amen.ski_storage"]["score"], 5.0)
        self.assertAlmostEqual(score.fact_score("rev.volume", c, {"rating": {"count": 100, "platforms": ["x"]}})[0], 3.5)

    def test_d_taksim_radius_and_area_fit(self):
        near = full_facts(cand("NEAR", options=[opt("T", "2 single beds", 100000)], coord=[41.0365, 28.9845]))
        e = ev(near, SEG_D)
        self.assertEqual(e["status"], "eliminated")
        self.assertTrue(any("탁심 광장" in r for r in e["eliminated_reasons"]))
        kar = full_facts(cand("KAR", options=[opt("T", "2 single beds", 100000)], coord=[41.0225, 28.9770],
                              area="Karakoy"))
        e2 = ev(kar, SEG_D)
        self.assertNotEqual(e2["status"], "eliminated")
        self.assertEqual(e2["categories"]["location"]["indicators"]["loc.area_fit"]["score"], 5.0)
        far = full_facts(cand("FAR", options=[opt("T", "2 single beds", 100000)], coord=[41.0100, 28.9550],
                              area="Laleli"))
        e3 = ev(far, SEG_D)
        self.assertEqual(e3["categories"]["location"]["indicators"]["loc.area_fit"]["score"], 3.0)
        self.assertEqual(e3["status"], "eliminated")  # non_preferred: eliminate
        self.assertTrue(any("선호 지역" in r for r in e3["eliminated_reasons"]))

    def test_availability_gate(self):
        a = full_facts(cand("AV", options=[opt("T", "2 single beds", 100000)]))
        u = full_facts(cand("UN", options=[opt("T", "2 single beds", 90000)]))
        u["availability"] = {"status": "unknown"}
        evs = [ev(a), ev(u)]
        rk = score.rank_segment(evs, SEG_A, CFG)
        self.assertEqual([p["id"] for p in rk["picks"]], ["AV"])
        self.assertEqual(rk["unconfirmed"], ["UN"])
        off = dict(CFG, evidence=dict(CFG["evidence"], require_confirmed_availability=False))
        rk2 = score.rank_segment([ev(a), ev(u)], SEG_A, off)
        self.assertEqual(len(rk2["picks"]), 2)


class RecordScriptTests(unittest.TestCase):
    """scripts/record.py: 브라우저로 확인한 값 기록."""

    def setUp(self):
        import record
        self.r = record
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name)
        (self.data / "D").mkdir()
        c = cand("D-x", name="Nabu Hotel", options=[opt("R", None, 50000, basis="reference")])
        c["availability"] = {"status": "unknown"}
        c["manual"] = {"options": [opt("T", "2 single beds", 120000, basis="neighbor_dated")]}
        c["facts"] = {"parking": {"type": "none"}}
        (self.data / "D" / "D-x.json").write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def load(self):
        return json.loads((self.data / "D" / "D-x.json").read_text(encoding="utf-8"))

    def test_option_replaces_neighbor_and_sets_available(self):
        self.r.main(["--data", str(self.data), "option", "--segment", "D", "--hotel", "nabu", "--name", "Std Twin",
                     "--bed", "2 single beds", "--total", "300000", "--site", "Booking.com",
                     "--cancel-until", "2026-12-29", "--source", "https://example.invalid"])
        c = self.load()
        self.assertEqual(len(c["manual"]["options"]), 1)
        self.assertEqual(c["manual"]["options"][0]["price"]["basis"], "dated")
        self.assertEqual(c["manual"]["availability"]["status"], "available")
        with self.assertRaises(SystemExit):  # 예약 가능 기록을 매진으로 덮으려면 --force
            self.r.main(["--data", str(self.data), "unavailable", "--segment", "D", "--hotel", "nabu"])

    def test_rating_fact_mention(self):
        self.r.main(["--data", str(self.data), "rating", "--segment", "D", "--hotel", "D-x", "--platform",
                     "booking.com", "--score", "8.6", "--count", "412", "--cat", "cleanliness=8.9"])
        self.r.main(["--data", str(self.data), "fact", "--segment", "D", "--hotel", "nabu", "--key",
                     "parking.walk_m", "--value", "50"])
        self.r.main(["--data", str(self.data), "mention", "--segment", "D", "--hotel", "nabu", "--indicator",
                     "bath.heating", "--pos", "3", "--neg", "1", "--note", "Booking 최근 20건"])
        c = self.load()
        self.assertEqual({r["platform"] for r in c["manual"]["ratings"]}, {"example", "booking.com"})
        self.assertEqual(c["manual"]["facts"]["parking"], {"type": "none", "walk_m": 50})
        self.assertEqual(c["manual"]["mentions"]["bath.heating"]["pos"], 3)
        with self.assertRaises(SystemExit):
            self.r.main(["--data", str(self.data), "fact", "--segment", "D", "--hotel", "zzz", "--key", "a",
                         "--value", "1"])


if __name__ == "__main__":
    unittest.main()

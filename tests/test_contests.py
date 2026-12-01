import datetime as dt
import json

from lab import contests

NOW = dt.datetime(2026, 12, 1, 23, 0, tzinfo=dt.timezone.utc)

C4 = {"data": {"audits": [
    {"slug": "2026-12-x", "title": "X", "status": "Active", "startTime": "2026-11-28T20:00:00.000Z",
     "endTime": "2026-12-20T20:00:00.000Z", "formattedAmount": "$120,000 in USDC", "auditType": "Audit",
     "codeAccess": "public", "repo": "https://github.com/code-423n4/2026-12-x", "hasMandatoryProofOfConcept": True},
    {"slug": "2026-04-y", "title": "Y", "status": "Completed", "startTime": "2026-04-01T20:00:00.000Z",
     "endTime": "2026-04-14T20:00:00.000Z", "formattedAmount": "$10,000 in USDC", "auditType": "Audit",
     "codeAccess": "public"}]}, "pagination": {}}

ITEM = {"id": "78a6e652-de09-435f-918d-471243508009", "name": "Morpho Midnight Adapter",
        "url": "https://cantina.xyz/competitions/78a6e652-de09-435f-918d-471243508009",
        "timeframe": {"start": "2026-11-23T12:40:00Z", "end": "2026-12-03T12:40:00Z"}, "status": "live",
        "currencyCode": "USDC", "totalRewardPot": "400000", "kycRequired": True, "totalFindings": 707,
        "kind": "public_contest", "entryFee": "30.00"}
BOUNTY = {"id": "11111111-2222-3333-4444-555555555555", "name": "Uniswap", "timeframe": {}, "status": "live",
          "currencyCode": "USDC", "totalRewardPot": "15500000", "kycRequired": True, "totalFindings": 1187,
          "kind": "public_bounty"}
# Sayfaya gömülü, kaçışlı JSON (gerçek sayfadaki biçim)
HTML = "<html><script>self.__next_f.push([1,\"" + json.dumps({"items": [ITEM, BOUNTY]}).replace('"', '\\"') + "\"])</script></html>"


def test_parse_code4rena_and_cantina():
    c4 = contests.parse_code4rena(C4)
    assert [c["name"] for c in c4] == ["X", "Y"] and c4[0]["reward_usd"] == 120000
    ca = contests.parse_cantina(HTML)
    assert [c["name"] for c in ca] == ["Morpho Midnight Adapter", "Uniswap"]
    assert ca[0]["entry_fee_usd"] == 30.0 and ca[0]["kyc"] is True and ca[0]["findings"] == 707


def test_build_separates_contests_bounties_and_scores():
    out = contests.build(C4, HTML, now=NOW)
    names = [r["name"] for r in out["active"]]
    assert names == ["X", "Morpho Midnight Adapter"]          # uzun süreli, az rekabetli önce
    assert out["active"][1]["days_left"] == 1.6 and out["active"][1]["fit_score"] < out["active"][0]["fit_score"]
    assert [b["name"] for b in out["bounties"]] == ["Uniswap"]
    assert [r["name"] for r in out["recent_closed"]] == ["Y"]


def test_run_survives_one_source_failing(tmp_path):
    class C:
        def get_json(self, url):
            raise TimeoutError("yok")

        def get(self, url):
            return HTML.encode()
    out = contests.run(tmp_path, C(), now=NOW)
    assert out["errors"][0]["source"] == "code4rena" and len(out["active"]) == 1
    assert (tmp_path / "research" / "contests" / "latest.json").exists()

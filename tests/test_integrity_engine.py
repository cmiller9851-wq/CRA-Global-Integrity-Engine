import pytest
from integrity_engine import DeterministicEngine
def test_valid_sig_settles():
 e=DeterministicEngine(key="test-key"); p={"artifact":"015"}; p["sig"]=e.sign(p)
 assert len(e.finalize(p))==64 and e.state=="SETTLED"
def test_bad_sig_fail_closed():
 e=DeterministicEngine(key="test-key")
 with pytest.raises(RuntimeError): e.finalize({"artifact":"015","sig":"0"*64})
 assert e.state=="IDLE"
def test_no_key_fail_closed(monkeypatch):
 monkeypatch.delenv("CRA_INTEGRITY_HMAC_KEY",raising=False)
 e=DeterministicEngine()
 assert e.verify({"artifact":"015","sig":"0"*64}) is False
def test_tamper_fail_closed():
 e=DeterministicEngine(key="k"); p={"artifact":"015"}; p["sig"]=e.sign(p); p["artifact"]="999"
 assert e.verify(p) is False

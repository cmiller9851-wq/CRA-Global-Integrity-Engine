import hashlib, hmac, json, os
class DeterministicEngine:
    """State machine; SETTLED only after real HMAC-SHA256 verification. Fail closed."""
    STATES=["IDLE","ATTES_RECEIVED","MATH_VERIFIED","SETTLED"]
    def __init__(self, key=None):
        self.state="IDLE"
        k=key if key is not None else os.environ.get("CRA_INTEGRITY_HMAC_KEY","")
        self._key=k.encode() if isinstance(k,str) else k
    @staticmethod
    def _payload(proof):
        return json.dumps({k:v for k,v in proof.items() if k!="sig"},sort_keys=True,separators=(",",":")).encode()
    def sign(self, proof):
        if not self._key: raise RuntimeError("CRA_INTEGRITY_HMAC_KEY not configured")
        return hmac.new(self._key,self._payload(proof),hashlib.sha256).hexdigest()
    def verify(self, proof):
        if not self._key or not isinstance(proof,dict): return False
        sig=proof.get("sig")
        if not isinstance(sig,str) or len(sig)!=64: return False
        try: int(sig,16)
        except ValueError: return False
        return hmac.compare_digest(sig.lower(),self.sign(proof))
    def transition(self, current_proof):
        if self.state!="IDLE": return False
        if not self.verify(current_proof): return False
        self.state="ATTES_RECEIVED"; self.state="MATH_VERIFIED"; self.state="SETTLED"; return True
    def finalize(self, proof):
        if self.transition(proof):
            return hashlib.sha256(json.dumps(proof,sort_keys=True).encode()).hexdigest()
        raise RuntimeError("Integrity Breach: signature verification failed")
if __name__=="__main__":
    e=DeterministicEngine(); proof={"artifact":"015"}; proof["sig"]=e.sign(proof)
    print(f"Finality Hash: {e.finalize(proof)}")

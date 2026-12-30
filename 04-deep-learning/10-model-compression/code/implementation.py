import math
def distillation_kl(teacher_logits: list[float], student_logits: list[float], T: float = 2.0) -> float:
    if len(teacher_logits) != len(student_logits) or not teacher_logits or T <= 0:
        raise ValueError("Invalid distillation inputs")
    def sm(zs):
        m = max(zs)
        ex = [math.exp((z - m) / T) for z in zs]
        s = sum(ex)
        return [e / s for e in ex]
    pt, ps = sm(teacher_logits), sm(student_logits)
    kl = sum(t * math.log(max(t, 1e-12) / max(s, 1e-12)) for t, s in zip(pt, ps) if t > 0)
    return (T * T) * kl

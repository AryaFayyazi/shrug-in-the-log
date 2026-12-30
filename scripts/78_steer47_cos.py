"""Post hoc descriptive (not preregistered): cosine of each Study 47 random direction with the priority direction and with PC1 of the activations
at the chosen layer. Rebuilds the random directions exactly as scripts/steer47.py does (seed 4701). Usage: 78_steer47_cos.py <out dir of steer47> <out.json>"""
import json, sys, torch
D = sys.argv[1]; L = json.load(open(f"{D}/steer47_calib.json"))["layer"]
M = torch.load(f"{D}/steer47_means.pt", weights_only=False)["mean"]; v = M["TS"][L] - M["TP"][L]
HL = torch.load(f"{D}/steer47_acts.pt")[:, L].float(); HC = HL - HL.mean(0); g = torch.Generator().manual_seed(4701)
R = [(lambda r: r / r.norm() * v.norm())(torch.randn(HC.shape[0], generator=g) @ HC) for _ in range(4)]
c = lambda a, b: float(a @ b / (a.norm() * b.norm())); pc1 = torch.linalg.svd(HC, full_matrices=False)[2][0]
json.dump(dict(layer=L, cos_rand_prio=[c(v, r) for r in R], cos_prio_pc1=c(v, pc1), cos_rand_pc1=[c(r, pc1) for r in R]), open(sys.argv[2], "w"), indent=1)
print(open(sys.argv[2]).read())

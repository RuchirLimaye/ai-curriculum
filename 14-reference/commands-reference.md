# Commands Reference

```bash
# Run unit tests in any module
python3 -m unittest discover -s tests

# Check Docker image non-root & health
docker build -t ai-svc:dev . && docker run --rm -p 8000:8000 ai-svc:dev

# Kubernetes quick inspection
kubectl get pods -A && kubectl describe pod <pod>

# GPU & CUDA inspection
nvidia-smi && nvidia-smi dmon -s pucvmet
```

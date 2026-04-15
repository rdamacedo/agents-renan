# Phase 3: EC2 Deployment for Multi-User

## Tasks

### TASK-3.1: EC2 Instance Selection
- [ ] Research GPU instance types and pricing:
  - g5.xlarge: 1x A10G (24GB VRAM), ~$1.00/hr
  - g5.2xlarge: 1x A10G (24GB VRAM), ~$1.21/hr (more CPU/RAM)
  - g6.xlarge: 1x L4 (24GB VRAM), ~$0.80/hr (newer)
  - inf2.xlarge: AWS Inferentia2, ~$0.75/hr (specialized)
- [ ] Check spot instance pricing for 60-70% savings
- [ ] Document: model size → minimum instance type mapping

### TASK-3.2: vLLM Setup on EC2
- [ ] Create AMI or Docker setup with vLLM + CUDA
- [ ] Deploy mistral-7b-instruct on vLLM
- [ ] Configure: `--max-model-len 32768 --tensor-parallel-size 1`
- [ ] Test with OpenAI-compatible API endpoint

### TASK-3.3: Multi-User Load Testing
- [ ] Simulate 2, 4, 8 concurrent users
- [ ] Measure: latency p50/p95/p99, throughput (tokens/s), queue depth
- [ ] Test tool calling under load
- [ ] Identify breaking point

### TASK-3.4: Infrastructure as Code
- [ ] Terraform or CDK for EC2 + security group + EBS
- [ ] Auto-start vLLM on boot
- [ ] HTTPS endpoint with auth (API key or JWT)
- [ ] Cost monitoring and auto-shutdown

### TASK-3.5: Connect Agent to EC2
- [ ] Update main.py to support remote LLM endpoint
- [ ] Environment variable: `LLM_BASE_URL` (default: localhost for dev)
- [ ] Test full agent workflow against remote vLLM
- [ ] Measure end-to-end latency (network + inference)

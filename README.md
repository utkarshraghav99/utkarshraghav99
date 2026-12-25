![Utkarsh Raghav — DevOps Engineer](./header.svg)

I work on **AWS to Google Cloud migrations**, Kubernetes deployments and release validation. My work covers the steps from reviewing a change through checking the live service after rollout.

[LinkedIn](https://www.linkedin.com/in/utkarsh-raghav-1755781b6/) · [Portfolio and demo instructions](https://github.com/utkarshraghav99/aws-to-gcp-kubernetes-migration/blob/main/PORTFOLIO.md)

## What if a healthy service returns the wrong price?

My independent labs use a small pricing API to test that scenario. During a [migration](https://github.com/utkarshraghav99/aws-to-gcp-kubernetes-migration/blob/main/cutover.py), the client checks the serving site and the price as traffic rises from **10% to 50% to 100%**. During a [release](https://github.com/utkarshraghav99/deployment-readiness-automation/blob/main/release.py), a wrong price triggers a rollback and a second check of the restored service.

## Kubernetes AIOps

[Incident triage and approved recovery](./kube-aiops) matches alerts to five runbooks with scikit-learn. Try the offline demo or review the guarded replica restore for a disposable kind cluster. Includes 13 tests and optional local Ollama summaries.

## Kubernetes FinOps

[CPU request review](./kube-finops) compares Kubernetes requests with seven days of Prometheus usage. Run the Python demo to see which container could release 740m of reserved CPU and which needs a capacity check.

## Selected projects

| Project | What GitHub Actions tests | Latest run |
|:---|:---|:---|
| [EKS to GKE rehearsal](https://github.com/utkarshraghav99/aws-to-gcp-kubernetes-migration) | Three traffic stages across two local Kubernetes clusters | [![Verify](https://github.com/utkarshraghav99/aws-to-gcp-kubernetes-migration/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/utkarshraghav99/aws-to-gcp-kubernetes-migration/actions/workflows/verify.yml) |
| [Release readiness](https://github.com/utkarshraghav99/deployment-readiness-automation) | Five simulated release and recovery scenarios | [![Verify](https://github.com/utkarshraghav99/deployment-readiness-automation/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/utkarshraghav99/deployment-readiness-automation/actions/workflows/verify.yml) |
| [CI/CD pipeline](https://github.com/utkarshraghav99/devops-cicd-automation) | Trivy scan and Helm deployments to Dev and QA | [![Verify](https://github.com/utkarshraghav99/devops-cicd-automation/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/utkarshraghav99/devops-cicd-automation/actions/workflows/verify.yml) |
| [AWS infrastructure](https://github.com/utkarshraghav99/aws-terraform-infrastructure) | Terraform validation and three mock plans | [![Verify](https://github.com/utkarshraghav99/aws-terraform-infrastructure/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/utkarshraghav99/aws-terraform-infrastructure/actions/workflows/verify.yml) |
| [Observability](https://github.com/utkarshraghav99/cloud-native-observability) | Docker Compose, Grafana health and Prometheus target status | [![Verify](https://github.com/utkarshraghav99/cloud-native-observability/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/utkarshraghav99/cloud-native-observability/actions/workflows/verify.yml) |

## Tools I use

![Kubernetes](https://img.shields.io/badge/Kubernetes-14334a?logo=kubernetes&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-14334a?logo=docker&logoColor=white) ![Terraform](https://img.shields.io/badge/Terraform-14334a?logo=terraform&logoColor=white) ![Helm](https://img.shields.io/badge/Helm-14334a?logo=helm&logoColor=white) ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-14334a?logo=githubactions&logoColor=white) ![Jenkins](https://img.shields.io/badge/Jenkins-14334a?logo=jenkins&logoColor=white) ![Python](https://img.shields.io/badge/Python-14334a?logo=python&logoColor=white) ![Prometheus](https://img.shields.io/badge/Prometheus-14334a?logo=prometheus&logoColor=white) ![Grafana](https://img.shields.io/badge/Grafana-14334a?logo=grafana&logoColor=white)

<details>
<summary>Try the failback test with Python 3 and Git</summary>

```bash
git clone https://github.com/utkarshraghav99/aws-to-gcp-kubernetes-migration.git
cd aws-to-gcp-kubernetes-migration
python3 test_cutover.py
```

The test deliberately sends requests to the wrong site. Look for `Failback verified: 10/10 requests on EKS`. This offline test simulates both sites and requires no cloud credentials.

</details>

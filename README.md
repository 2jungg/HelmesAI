# GCP Vertex AI 학습 스크립트 사용법

이 문서는 `train_on_gcp.sh` 스크립트를 사용하여 GCP Vertex AI에서 모델을 학습하는 방법을 설명합니다.

## 개요

`train_on_gcp.sh` 스크립트는 학습 과정을 효율적으로 관리하기 위해 두 가지 모드를 제공합니다.

1.  **`build` 모드**: 학습 환경이 포함된 Docker 이미지를 빌드하고 Google Artifact Registry에 업로드합니다. 소스 코드(`train.py` 등)나 의존성(`Dockerfile`)이 변경되었을 때 한 번만 실행하면 됩니다.
2.  **`submit` 모드**: 이미 빌드된 이미지를 사용하여 Vertex AI에 학습 작업을 제출합니다. 하이퍼파라미터(예: `epochs`)를 변경하여 반복적으로 학습을 실행할 때 사용합니다.

---

## 사전 준비

1.  **Google Cloud SDK 설치 및 인증**:
    *   [Google Cloud SDK](https://cloud.google.com/sdk/docs/install)가 로컬 컴퓨터에 설치되어 있어야 합니다.
    *   `gcloud auth login` 명령어를 실행하여 GCP 계정으로 로그인하세요.
    *   `gcloud auth application-default login` 명령어를 실행하여 애플리케이션 기본 인증을 설정하세요.

2.  **Docker 설치**:
    *   Docker가 로컬 컴퓨터에 설치되어 있어야 합니다.

---

## 사용 절차

### 1. 스크립트 설정

스크립트를 실행하기 전, `train_on_gcp.sh` 파일을 열어 상단의 **"사용자 설정"** 섹션을 자신의 환경에 맞게 수정해야 합니다.

```bash
# --- 사용자 설정 ---
# GCP 프로젝트 ID를 입력하세요.
export PROJECT_ID="[YOUR_PROJECT_ID]"
# 작업을 실행할 GCP 리전을 입력하세요. (예: us-central1, asia-northeast3)
export REGION="us-central1"
# Artifact Registry에 생성할 저장소 이름을 입력하세요.
export IMAGE_REPO_NAME="helmes-ai-repo"
# 사용할 머신 타입을 지정하세요.
export MACHINE_TYPE="n1-standard-4"
# 사용할 GPU 타입을 지정하세요. (사용하지 않으려면 비워두세요)
export ACCELERATOR_TYPE="NVIDIA_TESLA_T4"
# 사용할 GPU 개수를 지정하세요.
export ACCELERATOR_COUNT="1"
# --- 사용자 설정 종료 ---
```

*   `PROJECT_ID`: 실제 사용 중인 GCP 프로젝트의 ID로 변경하세요.
*   `REGION`: 원하는 리전으로 변경할 수 있습니다.
*   `MACHINE_TYPE`, `ACCELERATOR_TYPE` 등은 필요에 따라 변경할 수 있습니다.

### 2. 실행 권한 부여

터미널에서 다음 명령어를 실행하여 스크립트에 실행 권한을 부여합니다. 이 작업은 한 번만 수행하면 됩니다.

```bash
chmod +x train_on_gcp.sh
```

### 3. Docker 이미지 빌드 (필요 시)

학습 코드(`train.py`, `dataset.yaml` 등)나 `Dockerfile`의 내용이 변경된 경우, 다음 명령어를 실행하여 Docker 이미지를 다시 빌드하고 Artifact Registry에 푸시합니다.

```bash
./train_on_gcp.sh build
```

### 4. 학습 작업 제출

빌드된 이미지를 사용하여 Vertex AI에 학습 작업을 제출합니다. `submit` 모드 뒤에 `train.py` 스크립트에 전달할 인자들을 추가할 수 있습니다.

**기본 인자로 학습 실행:**

```bash
./train_on_gcp.sh submit
```

**`epochs`와 `model_name`을 변경하여 학습 실행:**

```bash
./train_on_gcp.sh submit --epochs 200 --model_name yolov8s.pt
```

스크립트가 실행되면 터미널에 작업 이름과 상태가 출력되며, 자세한 진행 상황은 GCP 콘솔의 Vertex AI > Jobs 페이지에서 확인할 수 있습니다.

#!/bin/bash

# ==============================================================================
# GCP Vertex AI 학습 작업을 위한 셸 스크립트
# ==============================================================================
#
# 이 스크립트는 두 가지 모드로 작동합니다:
#
# 1. build:
#    - 학습 환경이 포함된 Docker 이미지를 빌드하고 Google Artifact Registry에 푸시합니다.
#    - 사용법: ./train_on_gcp.sh build
#
# 2. submit:
#    - 이미 빌드된 Docker 이미지를 사용하여 Vertex AI에 학습 작업을 제출합니다.
#    - train.py에 전달할 인자들을 추가로 지정할 수 있습니다.
#    - 사용법: ./train_on_gcp.sh submit --epochs=100 --model_name=yolov8n.pt
#
# 사용 전, 아래 "사용자 설정" 섹션의 변수들을 자신의 환경에 맞게 수정해주세요.
#
# ==============================================================================

# 스크립트 실행 중 오류가 발생하면 즉시 중단
set -e

# --- 사용자 설정 ---
# GCP 프로젝트 ID를 입력하세요.
export PROJECT_ID="modified-cairn-471207-e2"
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

# 프로젝트 ID가 설정되었는지 확인
if [ "$PROJECT_ID" == "[YOUR_PROJECT_ID]" ]; then
  echo "오류: 스크립트를 실행하기 전에 'train_on_gcp.sh' 파일의 PROJECT_ID를 실제 GCP 프로젝트 ID로 수정해주세요."
  exit 1
fi


# --- 스크립트 내부 변수 (수정 불필요) ---
export IMAGE_URI="${REGION}-docker.pkg.dev/${PROJECT_ID}/${IMAGE_REPO_NAME}/yolov8-training:latest"
# --- 스크립트 내부 변수 종료 ---

# 사용법 안내 함수
usage() {
  echo "사용법: $0 [build|submit] [args...]"
  echo "  build: Docker 이미지를 빌드하고 Artifact Registry에 푸시합니다."
  echo "  submit [args...]: 이미 빌드된 이미지를 사용하여 학습 작업을 제출합니다."
  echo "    예: $0 submit --epochs 150 --model_name yolov8s.pt"
  exit 1
}

# 모드 선택
MODE=$1
shift

# 모드가 지정되지 않았으면 사용법 안내
if [ -z "$MODE" ]; then
  usage
fi

# 공통 환경 설정
setup_gcloud() {
  echo "=================================================="
  echo "GCP 환경 설정 및 서비스 활성화"
  echo "=================================================="
  echo "프로젝트 ID: $PROJECT_ID"
  echo "리전: $REGION"

  gcloud config set project $PROJECT_ID --quiet
  gcloud config set run/region $REGION --quiet

  echo "필요한 GCP 서비스 API를 활성화합니다..."
  gcloud services enable artifactregistry.googleapis.com aiplatform.googleapis.com
}

# Docker 이미지 빌드 및 푸시
build_and_push() {
  setup_gcloud

  echo "=================================================="
  echo "Docker 이미지 빌드 및 Artifact Registry에 푸시"
  echo "=================================================="

  # Artifact Registry 저장소가 없는 경우 생성
  if ! gcloud artifacts repositories describe $IMAGE_REPO_NAME --location=$REGION &>/dev/null; then
    echo "Artifact Registry 저장소 '$IMAGE_REPO_NAME'를 생성합니다..."
    gcloud artifacts repositories create $IMAGE_REPO_NAME \
        --repository-format=docker \
        --location=$REGION \
        --description="Docker repository for YOLOv8 training"
  else
    echo "Artifact Registry 저장소 '$IMAGE_REPO_NAME'가 이미 존재합니다."
  fi

  echo "gcloud를 통해 Docker 인증을 설정합니다..."
  gcloud auth configure-docker ${REGION}-docker.pkg.dev

  echo "Docker 이미지를 빌드합니다: $IMAGE_URI"
  docker build -t $IMAGE_URI .

  echo "Docker 이미지를 Artifact Registry에 푸시합니다..."
  docker push $IMAGE_URI

  echo "=================================================="
  echo "이미지 빌드 및 푸시가 완료되었습니다."
  echo "이미지 URI: $IMAGE_URI"
  echo "=================================================="
}

# Vertex AI 학습 작업 제출
submit_job() {
  setup_gcloud

  export JOB_NAME="yolov8_training_job_$(date +%Y%m%d_%H%M%S)"
  
  echo "=================================================="
  echo "Vertex AI 학습 작업 제출"
  echo "=================================================="
  echo "작업 이름: $JOB_NAME"
  echo "이미지 URI: $IMAGE_URI"
  echo "전달 인자: $@"

  gcloud ai custom-jobs create \
    --display-name=$JOB_NAME \
    --region=$REGION \
    --worker-pool-spec=machine-type=$MACHINE_TYPE,replica-count=1,accelerator-type=$ACCELERATOR_TYPE,accelerator-count=$ACCELERATOR_COUNT,container-image-uri=$IMAGE_URI \
    --args="python,train.py,$@"

  echo "=================================================="
  echo "Vertex AI 학습 작업 제출이 완료되었습니다."
  echo "GCP 콘솔에서 '$JOB_NAME' 작업의 진행 상황을 확인하세요."
  echo "=================================================="
}


# 모드에 따라 함수 실행
case "$MODE" in
  build)
    build_and_push
    ;;
  submit)
    submit_job "$@"
    ;;
  *)
    usage
    ;;
esac

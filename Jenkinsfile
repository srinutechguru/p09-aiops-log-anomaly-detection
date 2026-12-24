pipeline {
  agent any

  options {
    buildDiscarder(logRotator(numToKeepStr: '10'))
    disableConcurrentBuilds()
    timestamps()
  }

  environment {
    DOCKERHUB_USER = 'srinutechguru'
    IMAGE_NAME     = "${DOCKERHUB_USER}/p09-aiops-logs"
    IMAGE_TAG      = "v1.0.${BUILD_NUMBER}"
    GIT_REPO       = 'https://github.com/srinutechguru/p09-aiops-log-anomaly-detection.git'
    SLACK_CHANNEL  = '#srinutechguru-cicd'
  }

  stages {
    stage('1. Checkout') {
      steps {
        git branch: 'main', url: "${GIT_REPO}"
      }
    }

    stage('2. Python Syntax Check') {
      steps {
        sh 'python3 -m py_compile app/aiops_log_analysis.py'
      }
    }

    stage('3. Build Docker Image (Multi-Stage, Non-Root)') {
      steps {
        sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest ./app"
      }
    }

    stage('4. Smoke Test Container') {
      steps {
        sh "docker run --rm -e REPORT_FILE=/tmp/anomaly_report.json ${IMAGE_NAME}:${IMAGE_TAG}"
      }
    }

    stage('5. Trivy Security Scan') {
      steps {
        sh "trivy image --severity HIGH,CRITICAL --exit-code 0 ${IMAGE_NAME}:${IMAGE_TAG}"
      }
    }

    stage('6. Push to Docker Hub') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
          sh 'echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin'
          sh "docker push ${IMAGE_NAME}:${IMAGE_TAG} && docker push ${IMAGE_NAME}:latest"
        }
      }
    }

    stage('7. Deploy Job to dev') {
      steps {
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p09-dev --dry-run=client -o yaml | kubectl apply -f -'
          sh 'kubectl delete job aiops-log-analyzer -n p09-dev --ignore-not-found=true'
          sh "cd k8s/overlays/dev && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/dev'
          sh 'kubectl wait --for=condition=complete job/aiops-log-analyzer -n p09-dev --timeout=120s'
          sh 'kubectl logs job/aiops-log-analyzer -n p09-dev'
        }
      }
    }

    stage('8. Promote to qa') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to QA (p09-qa)?", ok: 'Promote to QA'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p09-qa --dry-run=client -o yaml | kubectl apply -f -'
          sh 'kubectl delete job aiops-log-analyzer -n p09-qa --ignore-not-found=true'
          sh "cd k8s/overlays/qa && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/qa'
          sh 'kubectl wait --for=condition=complete job/aiops-log-analyzer -n p09-qa --timeout=120s'
        }
      }
    }

    stage('9. Promote to perf') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to PERF (p09-perf)?", ok: 'Promote to PERF'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p09-perf --dry-run=client -o yaml | kubectl apply -f -'
          sh 'kubectl delete job aiops-log-analyzer -n p09-perf --ignore-not-found=true'
          sh "cd k8s/overlays/perf && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/perf'
          sh 'kubectl wait --for=condition=complete job/aiops-log-analyzer -n p09-perf --timeout=120s'
        }
      }
    }

    stage('10. Promote to uat') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to UAT (p09-uat)?", ok: 'Promote to UAT'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p09-uat --dry-run=client -o yaml | kubectl apply -f -'
          sh 'kubectl delete job aiops-log-analyzer -n p09-uat --ignore-not-found=true'
          sh "cd k8s/overlays/uat && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/uat'
          sh 'kubectl wait --for=condition=complete job/aiops-log-analyzer -n p09-uat --timeout=120s'
        }
      }
    }

    stage('11. Promote to pre-prod') {
      steps {
        input message: "Approve promotion of ${IMAGE_TAG} to PRE-PROD (p09-pre-prod)?", ok: 'Promote to PRE-PROD'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p09-pre-prod --dry-run=client -o yaml | kubectl apply -f -'
          sh 'kubectl delete job aiops-log-analyzer -n p09-pre-prod --ignore-not-found=true'
          sh "cd k8s/overlays/pre-prod && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/pre-prod'
          sh 'kubectl wait --for=condition=complete job/aiops-log-analyzer -n p09-pre-prod --timeout=120s'
        }
      }
    }

    stage('12. Promote to prod') {
      steps {
        input message: "Approve FINAL promotion of ${IMAGE_TAG} to PROD (p09-prod)?", ok: 'Deploy PROD'
        withCredentials([file(credentialsId: 'kind-cka-kubeconfig', variable: 'KUBECONFIG')]) {
          sh 'kubectl create namespace p09-prod --dry-run=client -o yaml | kubectl apply -f -'
          sh 'kubectl delete job aiops-log-analyzer -n p09-prod --ignore-not-found=true'
          sh "cd k8s/overlays/prod && kustomize edit set image ${IMAGE_NAME}=${IMAGE_NAME}:${IMAGE_TAG}"
          sh 'kubectl apply -k k8s/overlays/prod'
          sh 'kubectl wait --for=condition=complete job/aiops-log-analyzer -n p09-prod --timeout=120s'
        }
      }
    }
  }

  post {
    success {
      withCredentials([string(credentialsId: 'slack-webhook-url', variable: 'SLACK_WEBHOOK')]) {
        sh """
          curl -sf -X POST -H 'Content-type: application/json' \
            --data '{"text":"✅ [SUCCESS] p09-aiops-logs ${IMAGE_TAG} pipeline completed (#${BUILD_NUMBER})"}' \
            "\$SLACK_WEBHOOK" || true
        """
      }
    }
    failure {
      withCredentials([string(credentialsId: 'slack-webhook-url', variable: 'SLACK_WEBHOOK')]) {
        sh """
          curl -sf -X POST -H 'Content-type: application/json' \
            --data '{"text":"🚨 [FAILED] p09-aiops-logs ${IMAGE_TAG} failed at build #${BUILD_NUMBER} — check Jenkins logs."}' \
            "\$SLACK_WEBHOOK" || true
        """
      }
    }
    always {
      cleanWs()
    }
  }
}

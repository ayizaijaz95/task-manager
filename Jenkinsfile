pipeline {
  agent any
  triggers { pollSCM('H/2 * * * *') }
  environment {
    IMAGE = "ayizaijaz977/task-manager:jenkins-${BUILD_NUMBER}"
    APP = 'task-manager-ayiza'
    RG = 'rg-task-manager'
    TENANT = 'e1a9ccb7-3522-48ce-a85b-ba1de047410f'
    SUB = 'f0b7882f-3c8f-443d-bf4c-befe26d2583b'
   APP_URL = 'https://task-manager-ayiza-ekdwckf6ezhsbycv.eastasia-01.azurewebsites.net/login'
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Install Dependencies') {
      steps { sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements.txt pytest' }
    }
    stage('Build') { steps { sh '.venv/bin/python -m py_compile app.py' } }
    stage('Test') {
      steps { sh 'APP_PASSWORD=ci-test-only .venv/bin/python -m pytest -v' }
    }
    stage('Docker Build') { steps { sh 'docker build -t $IMAGE .' } }
    stage('Publish Image') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DU', passwordVariable: 'DP')]) {
          sh 'echo "$DP" | docker login -u "$DU" --password-stdin && docker push $IMAGE'
        }
      }
    }
    stage('Deploy') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'azure-sp', usernameVariable: 'AID', passwordVariable: 'ASECRET')]) {
          sh '''
            az login --service-principal -u "$AID" -p "$ASECRET" --tenant "$TENANT" --output none
            az account set --subscription "$SUB"
            az webapp config container set -n "$APP" -g "$RG" --container-image-name "$IMAGE" --output none
            az webapp restart -n "$APP" -g "$RG"
          '''
        }
      }
    }
    stage('Verify') {
      steps { sh 'curl --fail --retry 10 --retry-delay 15 --retry-all-errors "$APP_URL"' }
    }
  }
  post { always { sh 'docker logout; az logout || true' } }
}
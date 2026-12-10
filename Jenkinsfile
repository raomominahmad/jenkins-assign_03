
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        COMPOSE_PROJECT_NAME = 'taskflow'
    }

    stages {

        stage('Prepare Environment') {
            steps {
                withCredentials([
                    string(credentialsId: 'taskflow-mysql-root-password', variable: 'MYSQL_ROOT_PASSWORD'),
                    string(credentialsId: 'taskflow-mysql-password', variable: 'MYSQL_PASSWORD')
                ]) {
                    sh '''
                        umask 077
                        printf 'MYSQL_ROOT_PASSWORD=%s\\nMYSQL_DATABASE=taskflow\\nMYSQL_USER=taskuser\\nMYSQL_PASSWORD=%s\\n' "$MYSQL_ROOT_PASSWORD" "$MYSQL_PASSWORD" > .env
                    '''
                }
            }
        }

        stage('Code Linting') {
            steps {
                sh '''
                    docker run --rm \
                      -v "$WORKSPACE:/app" \
                      -w /app \
                      python:3.12-slim \
                      sh -c "pip install --no-cache-dir ruff==0.14.10 && ruff check app/"
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker compose build app'
            }
        }

        stage('Deploy Application') {
            steps {
                sh '''
                    docker compose up -d db app

                    for i in $(seq 1 30); do
                        if curl -fsS http://localhost:5000/health; then
                            echo "Application is healthy."
                            exit 0
                        fi
                        sleep 2
                    done

                    echo "Application health check failed."
                    exit 1
                '''
            }
        }

        stage('Selenium Automated Tests') {
            steps {
                sh '''
                    mkdir -p test-results

                    docker compose up -d selenium

                    sleep 15

                    docker build -f Dockerfile.test -t taskflow-tests:${BUILD_NUMBER} .

                    APP_IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' taskflow-app)

                    docker run --rm \
                      --network taskflow_default \
                      -e SELENIUM_REMOTE_URL=http://selenium:4444/wd/hub \
                      -e APP_URL=http://${APP_IP}:5000 \
                      -v "$WORKSPACE/test-results:/results" \
                      taskflow-tests:${BUILD_NUMBER} \
                      pytest -v --junitxml=/results/report.xml tests/
                '''
            }
        }
    }

    post {
        always {
            junit testResults: 'test-results/report.xml', allowEmptyResults: true

            archiveArtifacts artifacts: 'test-results/report.xml', allowEmptyArchive: true

            sh 'docker compose stop selenium || true'
        }

        success {
            echo 'TaskFlow CI/CD Pipeline completed successfully!'
        }

        failure {
            echo 'TaskFlow CI/CD Pipeline failed. Check the console output.'
        }
    }
}

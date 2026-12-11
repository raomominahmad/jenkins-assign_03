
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
                    string(credentialsId: 'MYSQL_ROOT_PASSWORD', variable: 'MYSQL_ROOT_PASSWORD'),
                    string(credentialsId: 'MYSQL_PASSWORD', variable: 'MYSQL_PASSWORD')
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
            emailext(
                to: 'mominahmad3u17@gmail.com',
                subject: "SUCCESS: TaskFlow Build #${BUILD_NUMBER}",
                body: """
                    <h2>TaskFlow CI/CD Pipeline Successful</h2>
                    <p><b>Build Number:</b> #${BUILD_NUMBER}</p>
                    <p><b>Status:</b> SUCCESS</p>
                    <p><b>Jenkins Build URL:</b> <a href="${BUILD_URL}">${BUILD_URL}</a></p>
                    <p>All pipeline stages completed successfully.</p>
                    <p>The Selenium JUnit test report is attached.</p>
                """,
                mimeType: 'text/html',
                attachmentsPattern: 'test-results/report.xml'
            )
        }

        failure {
            emailext(
                to: 'YOUR_GMAIL_ADDRESS',
                subject: "FAILURE: TaskFlow Build #${BUILD_NUMBER}",
                body: """
                    <h2>TaskFlow CI/CD Pipeline Failed</h2>
                    <p><b>Build Number:</b> #${BUILD_NUMBER}</p>
                    <p><b>Status:</b> FAILURE</p>
                    <p><b>Jenkins Build URL:</b> <a href="${BUILD_URL}">${BUILD_URL}</a></p>
                    <p>Please check the Jenkins Console Output to identify the failure.</p>
                    <p>The Selenium JUnit test report is attached if available.</p>
                """,
                mimeType: 'text/html',
                attachmentsPattern: 'test-results/report.xml'
            )
        }
    }
}


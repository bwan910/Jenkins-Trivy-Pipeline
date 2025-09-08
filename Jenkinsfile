pipeline {
    agent any

    environment {
        GIT_REPO = '<GIT_URL>' // Replace with the actual Git repository URL
        GIT_CRED_USERNAME = credentials('git-username-id')
        GIT_CRED_PASSWORD = credentials('git-password-id')
        JENKINS_PASSWORD =  credentials('file-server-password')
        BASE_WORKSPACE = "${env.WORKSPACE}/<PROJECT_FOLDER>"
        FILE_SERVER_IP = credentials('file-server-ip')
        FILE_SERVER_USERNAME = credentials('file-server-username')
        FILE_SERVER_PASSWORD = credentials('file-server-password')
        
    }

    stages {
        stage('Clone Code & Fetch Repo Info') {
            steps {
                script {
                    sh "git clone --no-checkout http://${GIT_CRED_USERNAME}:${GIT_CRED_PASSWORD}@${GIT_REPO} ${BASE_WORKSPACE}"
                    dir("${BASE_WORKSPACE}") {
                        sh "git fetch --all"
                    }
                    env.REPO_FOLDER_NAME = GIT_REPO.tokenize('/').last().replaceAll('.git$', '')
                }
            }
        }

        stage('Select Git Branch or Tag & Checkout Code') {
            steps {
                script {
                    def sourceType = input message: 'Build from branch or tag?', parameters: [choice(name: 'Source Type', choices: ['branch', 'tag'])]
                    def options = []

                    if (sourceType == 'branch') {
                        options = sh(script: "git -C ${BASE_WORKSPACE} branch -r | grep -v '\\->' | sed 's/origin\\///' | sort", returnStdout: true).trim().split("\n")
                    } else {
                        options = sh(script: "git -C ${BASE_WORKSPACE} tag --sort=-creatordate", returnStdout: true).trim().split("\n")
                    }

                    def selectedRef = input message: "Select a ${sourceType} to build", parameters: [choice(name: 'Ref', choices: options.join("\n"))]

                    dir("${BASE_WORKSPACE}") {
                        sh "git checkout ${sourceType == 'branch' ? selectedRef : 'tags/' + selectedRef}"
                    }

                }
            }
        }


        stage('Cleanup old files') {
            steps {
                sh """
                    echo "Cleaning old SBOM files..."
                    whoami
                    echo "${JENKINS_PASSWORD}" | su - <USER> -c "rm -f <PATH>/sbom.json" // Replace with the actual path
                    echo "${JENKINS_PASSWORD}" | su - <USER> -c "rm -f <PATH>/sbom-*.html"  // Replace with the actual path
                """
            }
        }

        stage('Generate SBOM & Copy to File Server') {
            steps {
                sh """
                    echo "${JENKINS_PASSWORD}" | su - <USER> -c 'python3 <PATH>/sbom_export.py "${BASE_WORKSPACE}"'
                """
                // Copy SBOM HTML to the FILE server
                echo "Copying SBOM HTML files"
                sh """
                    sshpass -p "${FILE_SERVER_PASSWORD}" ssh -o StrictHostKeyChecking=no ${FILE_SERVER_USERNAME}@${FILE_SERVER_IP} \
                        "echo '${JENKINS_PASSWORD}' | su - <USER> -c 'rm -f <PATH>/sbom-*.html'"
                    echo "${JENKINS_PASSWORD}" | su - <USER> -c "sshpass -p '${FILE_SERVER_PASSWORD}' scp -r -o StrictHostKeyChecking=no <PATH>/sbom-*.html ${FILE_SERVER_USERNAME}@${FILE_SERVER_IP}:<REMOTE_PATH>/"

                """
            }
        }
 
    }

    post {
        always {
            cleanWs()  // Clean workspace after the build
        }
    }
    
}

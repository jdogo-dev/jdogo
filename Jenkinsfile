// jdogo: build, test, scan and deploy the playground API at https://api.jdogo.dev
//
// The website, docs and playground UI are built and deployed by the jdogo-website pipeline from the
// jdogo-dev/jdogo-website repository. This pipeline only ships the Java API they call.
//
// Pipeline flow:
//   Maven build and tests -> Docker image -> Trivy scan + SBOM -> push to private registry (by digest)
//   -> Coolify deploy (Traefik, Let's Encrypt) -> health & API verification.
//
// Pull-request and non-main builds stop after the scans; only main deploys.
//
// Credentials (configured in Jenkins > Manage Jenkins > Credentials):
//   docker-registry-cred      Username and password for Docker container registry
//   coolify-api-token         Secret text: Coolify API token
//   github-jdogo-dev          (Optional) GitHub credential for private submodule checkout
//   sonarqube-analysis-token  (Optional) Secret text: SonarQube token (used when SONAR_HOST_URL is set)
pipeline {
  agent any

  options {
    disableConcurrentBuilds()
    buildDiscarder(logRotator(numToKeepStr: '20'))
    timeout(time: 60, unit: 'MINUTES')
    timestamps()
  }

  parameters {
    string(name: 'PROJECT_NAME', defaultValue: 'JDogo', description: 'Coolify project name')
    string(name: 'ENVIRONMENT_NAME', defaultValue: 'production', description: 'Coolify environment name')
    string(name: 'SERVER_NAME', defaultValue: (env.COOLIFY_SERVER_NAME ?: 'primary'), description: 'Coolify infrastructure server name')
    string(name: 'PUBLIC_DOMAIN', defaultValue: 'jdogo.dev', description: 'Website domain; the API is served at api.<domain> and allows this origin (CORS)')
    string(name: 'STAGING_DOMAIN', defaultValue: 'staging.jdogo.dev', description: 'Domain the staging branch deploys to (the API is api.<domain>)')
    booleanParam(name: 'DEPLOY', defaultValue: true, description: 'Deploy after a successful build of main (production) or staging (staging)')
    booleanParam(name: 'DEBUG', defaultValue: false, description: 'Verbose pipeline logging')
  }

  environment {
    REGISTRY = "${env.REGISTRY ?: 'registry.example.com'}"
    REGISTRY_HTTP_URL = "${env.REGISTRY_HTTP_URL ?: ('https://' + env.REGISTRY)}"
    COOLIFY_URL = "${env.COOLIFY_URL ?: 'https://coolify.example.com'}"
    IMAGE_NAME = "jdogo-playground"
    LATEST_IMAGE = "${env.REGISTRY ?: 'registry.example.com'}/${env.IMAGE_NAME}:latest"
    DEPLOY_COMPOSE_FILE = "docker-compose.coolify.yml"
    SHARED_M2_VOLUME = "jenkins-shared-m2"
    SHARED_SONAR_CACHE_VOLUME = "jenkins-sonar-cache"
    SONAR_HOST_URL = "${env.SONAR_HOST_URL ?: ''}"
    DOCKER_BUILDKIT = "1"
    MAVEN_IMAGE = "maven:3.9.12-eclipse-temurin-17@sha256:a0603aab698040d9c94259f379ec0487da1678560748d6c7508483034033c53d"
    ALPINE_IMAGE = "alpine:3.23@sha256:fd791d74b68913cbb027c6546007b3f0d3bc45125f797758156952bc2d6daf40"
    GITLEAKS_IMAGE = "ghcr.io/gitleaks/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f"
    SONAR_SCANNER_IMAGE = "sonarsource/sonar-scanner-cli:11@sha256:46341f2c2dc560381414e90347885f5cddc716db080adcbafc1cac13e1473094"
    TRIVY_IMAGE = "aquasec/trivy:0.74.0@sha256:62b1e65e8869bc4b4c6aa4fa2b21595256c7c2f6018a9d9ad61caf87187c1969"
    SYFT_IMAGE = "anchore/syft:v1.51.1@sha256:95fe0835e5bebc6f8b1f8acef68d47d63d594ef4c0f25c097ff853b23cbac74c"
  }

  stages {
    stage('Resolve Image Tag') {
      steps {
        script {
          def gitSha = sh(script: 'git rev-parse --short=12 HEAD', returnStdout: true).trim()
          env.IMAGE_TAG = "${gitSha}-${env.BUILD_NUMBER}"
          env.FULL_IMAGE = "${env.REGISTRY}/${env.IMAGE_NAME}:${env.IMAGE_TAG}"
          // main deploys production; the staging branch deploys api.staging.<domain>; everything else only builds and scans
          def branch = env.BRANCH_NAME ?: 'main'
          def staging = !env.CHANGE_ID && branch == 'staging'
          def production = !env.CHANGE_ID && branch == 'main'
          env.TARGET_ENV = staging ? 'staging' : 'production'
          env.COOLIFY_ENV = staging ? 'staging' : params.ENVIRONMENT_NAME
          env.PUBLIC_DOMAIN = staging ? params.STAGING_DOMAIN : params.PUBLIC_DOMAIN
          env.PUBLIC_URL = "https://api.${env.PUBLIC_DOMAIN}"
          env.SITE_ORIGIN = "https://${env.PUBLIC_DOMAIN}"
          env.SERVICE_NAME = staging ? 'jdogo-playground-staging' : 'jdogo-playground'
          env.ROUTER = staging ? 'jdogo-api-staging' : 'jdogo-api'
          env.DEPLOY_ENABLED = (params.DEPLOY && (staging || production)) ? 'true' : 'false'
          echo "Image: ${env.FULL_IMAGE} (deploy: ${env.DEPLOY_ENABLED}, target: ${env.TARGET_ENV} at ${env.PUBLIC_URL})"
        }
      }
    }

    stage('Resolve Workspace Mount') {
      steps {
        script {
          env.JENKINS_HOME_SOURCE = sh(
            script: '''docker inspect "$HOSTNAME" --format '{{range .Mounts}}{{if eq .Destination "/var/jenkins_home"}}{{.Source}}{{end}}{{end}}' ''',
            returnStdout: true
          ).trim()
          if (!env.JENKINS_HOME_SOURCE) {
            error 'Could not resolve the host mount backing /var/jenkins_home in the Jenkins container.'
          }
          env.HOST_WORKSPACE = "${env.JENKINS_HOME_SOURCE}/workspace/${env.JOB_NAME}"
          if (params.DEBUG) { echo "Host workspace: ${env.HOST_WORKSPACE}" }
        }
      }
    }

    stage('Fetch Spec and SDK Submodules') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'github-jdogo-dev', usernameVariable: 'GH_USER', passwordVariable: 'GH_TOKEN')]) {
          sh '''
            git submodule sync --recursive
            git -c credential.helper= -c 'credential.helper=!f() { echo "username=$GH_USER"; echo "password=$GH_TOKEN"; }; f' submodule update --init --recursive
          '''
        }
      }
    }

    stage('Cleanup Build Caches') {
      steps {
        sh '''
          docker run --rm -v "$HOST_WORKSPACE":/workspace "$ALPINE_IMAGE" \
            sh -c 'find /workspace -maxdepth 3 -type d -name target -prune -exec rm -rf {} +; rm -rf /workspace/app.jar.sha256 /workspace/sonar-work'
          docker images "$REGISTRY/$IMAGE_NAME" --format '{{.Repository}}:{{.Tag}}' | grep -v ':latest$' | xargs -r docker image rm -f 2>/dev/null || true
        '''
      }
    }

    stage('Scan Repository for Secrets') {
      steps {
        sh '''
          docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -w /repo \
            -v "$HOST_WORKSPACE":/repo:ro "$GITLEAKS_IMAGE" \
            dir . --config=/repo/.gitleaks.toml --no-banner --no-color --redact
        '''
      }
    }

    stage('Build and Test with Maven') {
      steps {
        sh '''
          docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp \
            -v "$HOST_WORKSPACE":/workspace -v "$SHARED_M2_VOLUME":/tmp/.m2 \
            --entrypoint /bin/sh "$MAVEN_IMAGE" \
            -c 'cd /workspace && mkdir -p /tmp/.m2/repository && mvn -B -Dmaven.repo.local=/tmp/.m2/repository clean verify'
          sha256sum jdogo-playground/target/jdogo-playground-[0-9]*[0-9].jar | awk '{print $1}' > app.jar.sha256
          echo "Workspace commit: $(git rev-parse HEAD), jar sha256: $(cat app.jar.sha256)"
        '''
        junit allowEmptyResults: true, testResults: '**/target/surefire-reports/*.xml'
      }
    }

    stage('SonarQube Analysis & Quality Gate') {
      when { expression { env.SONAR_HOST_URL?.trim() } }
      steps {
        withCredentials([string(credentialsId: 'sonarqube-analysis-token', variable: 'SONAR_TOKEN')]) {
          sh '''
            set -eu
            trap 'rm -rf sonar-work' EXIT
            rm -rf sonar-work && mkdir -p sonar-work
            docker run --rm -v "$SHARED_SONAR_CACHE_VOLUME":/tmp/sonar-cache "$ALPINE_IMAGE" \
              sh -c "mkdir -p /tmp/sonar-cache && chown -R $(id -u):$(id -g) /tmp/sonar-cache"
            docker run --rm --network coolify --user "$(id -u):$(id -g)" \
              -e HOME=/tmp/sonar-work \
              -e SONAR_USER_HOME=/tmp/sonar-cache \
              -e SONAR_HOST_URL="$SONAR_HOST_URL" \
              -e SONAR_TOKEN="$SONAR_TOKEN" \
              -v "$HOST_WORKSPACE":/usr/src:ro \
              -v "$HOST_WORKSPACE/sonar-work":/tmp/sonar-work \
              -v "$SHARED_SONAR_CACHE_VOLUME":/tmp/sonar-cache \
              -w /usr/src \
              "$SONAR_SCANNER_IMAGE" \
              -Dsonar.projectKey="$IMAGE_NAME" \
              -Dsonar.projectName="$IMAGE_NAME" \
              -Dsonar.projectVersion="$IMAGE_TAG" \
              -Dsonar.working.directory=/tmp/sonar-work/.scannerwork \
              -Dsonar.qualitygate.wait=true \
              -Dsonar.qualitygate.timeout=300 \
              -Dsonar.sources=jdogo-playground/src/main,jdogo-examples/src/main,jdogo-benchmarks/src/main \
              -Dsonar.java.binaries=jdogo-playground/target/classes,jdogo-examples/target/classes,jdogo-benchmarks/target/classes
          '''
        }
      }
    }

    stage('Build Docker Image') {
      steps {
        sh '''
          docker image rm -f "$FULL_IMAGE" "$LATEST_IMAGE" 2>/dev/null || true
          docker build --pull --no-cache \
            --label "org.opencontainers.image.revision=$(git rev-parse HEAD)" \
            --label "org.opencontainers.image.version=$IMAGE_TAG" \
            -t "$FULL_IMAGE" -t "$LATEST_IMAGE" .
          IMAGE_JAR_SHA=$(docker run --rm --entrypoint sha256sum "$FULL_IMAGE" /app/jdogo-playground.jar | awk '{print $1}')
          if [ "$IMAGE_JAR_SHA" != "$(cat app.jar.sha256)" ]; then
            echo "The image does not contain the jar Maven just built."
            exit 1
          fi
        '''
      }
    }

    stage('Smoke Test the Image') {
      steps {
        sh '''
          name="jdogo-smoke-$BUILD_NUMBER"
          trap 'docker rm -f "$name" >/dev/null 2>&1 || true' EXIT
          docker run -d --name "$name" -e JDOGO_RELEASE_ID="$IMAGE_TAG" "$FULL_IMAGE" >/dev/null
          for i in $(seq 60); do
            if docker exec "$name" curl -fsS http://127.0.0.1:8090/api/health 2>/dev/null | grep -q "\\"release\\":\\"$IMAGE_TAG\\""; then break; fi
            sleep 2
          done
          docker exec "$name" curl -fsS http://127.0.0.1:8090/api/health | grep -q "\\"release\\":\\"$IMAGE_TAG\\""
          docker exec "$name" curl -fsS http://127.0.0.1:8090/ | grep -q '"service":"jdogo-playground-api"'
          test "$(docker exec "$name" curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8090/playground)" = "404"
          docker exec "$name" curl -fsS -X POST -H 'Content-Type: application/json' \
            -d '{"data":[{"id":1,"name":"a"},{"id":2,"name":"b"}],"mode":"compact"}' \
            http://127.0.0.1:8090/api/encode | grep -q '"text"'
        '''
      }
    }

    stage('Scan Image and Produce SBOM') {
      steps {
        sh '''
          docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v jenkins-trivy-cache:/root/.cache \
            "$TRIVY_IMAGE" image --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed \
            --exit-code 1 --no-progress "$FULL_IMAGE"
          mkdir -p target
          docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v "$HOST_WORKSPACE/target":/output \
            "$SYFT_IMAGE" "$FULL_IMAGE" -o cyclonedx-json=/output/container-sbom.cdx.json
        '''
        archiveArtifacts artifacts: 'target/*.cdx.json', fingerprint: true
      }
    }

    stage('Verify Registry Access') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        sh '''
          REGISTRY_STATUS=$(curl -sS -o /dev/null -w "%{http_code}" "$REGISTRY_HTTP_URL/v2/")
          if [ "$REGISTRY_STATUS" != "200" ] && [ "$REGISTRY_STATUS" != "401" ]; then
            echo "Registry $REGISTRY_HTTP_URL/v2/ is not reachable as expected. HTTP $REGISTRY_STATUS"
            exit 1
          fi
        '''
      }
    }

    stage('Push Docker Image') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        withCredentials([usernamePassword(credentialsId: 'docker-registry-cred', usernameVariable: 'REGISTRY_USER', passwordVariable: 'REGISTRY_PASS')]) {
          sh '''
            echo "$REGISTRY_PASS" | docker login "$REGISTRY" -u "$REGISTRY_USER" --password-stdin
            docker push "$FULL_IMAGE"
            docker push "$LATEST_IMAGE"
          '''
          script {
            env.IMAGE_DIGEST = sh(
              script: '''docker buildx imagetools inspect "$FULL_IMAGE" --format '{{json .Manifest}}' | jq -r '.digest' ''',
              returnStdout: true
            ).trim()
            if (!(env.IMAGE_DIGEST ==~ /^sha256:[0-9a-f]{64}$/)) {
              error 'Registry did not return a valid immutable image digest.'
            }
            env.DEPLOY_IMAGE = "${env.REGISTRY}/${env.IMAGE_NAME}@${env.IMAGE_DIGEST}"
            echo "Immutable deploy image: ${env.DEPLOY_IMAGE}"
          }
        }
      }
    }

    stage('Enforce Registry Retention') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        retry(2) {
          withCredentials([usernamePassword(credentialsId: 'docker-registry-cred', usernameVariable: 'REGISTRY_USER', passwordVariable: 'REGISTRY_PASS')]) {
            sh 'KEEP_COUNT=3 DRY_RUN=false bash "$WORKSPACE/.jenkins/cleanup-registry-tags.sh"'
          }
        }
      }
    }

    stage('Validate Coolify Compose') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        sh '''
          rendered_compose="$(mktemp)"
          trap 'rm -f "$rendered_compose"' EXIT
          export JDOGO_IMAGE="$DEPLOY_IMAGE" JDOGO_RELEASE_ID="$IMAGE_TAG" PUBLIC_DOMAIN="$PUBLIC_DOMAIN"
          envsubst '${JDOGO_IMAGE} ${JDOGO_RELEASE_ID} ${PUBLIC_DOMAIN} ${SERVICE_NAME} ${ROUTER}' < "$WORKSPACE/$DEPLOY_COMPOSE_FILE" > "$rendered_compose"
          grep -q "$DEPLOY_IMAGE" "$rendered_compose"
          if docker compose version >/dev/null 2>&1; then
            docker compose -f "$rendered_compose" config --quiet
          fi
        '''
      }
    }

    stage('Resolve Coolify Project') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        withCredentials([string(credentialsId: 'coolify-api-token', variable: 'API_TOKEN')]) {
          script {
            def projectUuid = sh(
              script: """
                curl -s "$COOLIFY_URL/api/v1/projects" \
                  -H "Authorization: Bearer $API_TOKEN" |
                jq -r --arg name "$PROJECT_NAME" '
                  .[] | select(.name==\$name) | .uuid
                ' | head -n 1
              """,
              returnStdout: true
            ).trim()

            if (!projectUuid) {
              projectUuid = sh(
                script: """
                  curl -s -X POST "$COOLIFY_URL/api/v1/projects" \
                    -H "Authorization: Bearer $API_TOKEN" \
                    -H "Content-Type: application/json" \
                    -d "{\\"name\\": \\\"$PROJECT_NAME\\\", \\\"description\\": \\\"Managed by Jenkins for $SERVICE_NAME\\\"}" |
                  jq -r '.uuid // empty'
                """,
                returnStdout: true
              ).trim()
            }

            if (!projectUuid) {
              error "Could not resolve or create Coolify project: ${params.PROJECT_NAME}"
            }

            env.PROJECT_UUID = projectUuid
            echo "Coolify project UUID: ${env.PROJECT_UUID}"
          }
        }
      }
    }

    stage('Resolve Coolify Environment') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        withCredentials([string(credentialsId: 'coolify-api-token', variable: 'API_TOKEN')]) {
          script {
            def environmentUuid = sh(
              script: """
                curl -s "$COOLIFY_URL/api/v1/projects/${PROJECT_UUID}/environments" \
                  -H "Authorization: Bearer $API_TOKEN" |
                jq -r --arg name "$COOLIFY_ENV" '
                  .[] | select(.name==\$name) | .uuid
                ' | head -n 1
              """,
              returnStdout: true
            ).trim()

            if (!environmentUuid) {
              environmentUuid = sh(
                script: """
                  curl -s -X POST "$COOLIFY_URL/api/v1/projects/${PROJECT_UUID}/environments" \
                    -H "Authorization: Bearer $API_TOKEN" \
                    -H "Content-Type: application/json" \
                    -d "{\\"name\\": \\\"$COOLIFY_ENV\\\"}" |
                  jq -r '.uuid // empty'
                """,
                returnStdout: true
              ).trim()
            }

            if (!environmentUuid) {
              error "Could not resolve or create Coolify environment: ${env.COOLIFY_ENV}"
            }

            env.ENVIRONMENT_UUID = environmentUuid
            echo "Coolify environment UUID: ${env.ENVIRONMENT_UUID}"
          }
        }
      }
    }

    stage('Resolve Coolify Server') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        withCredentials([string(credentialsId: 'coolify-api-token', variable: 'API_TOKEN')]) {
          script {
            def serverUuid = sh(
              script: '''
                curl -s "$COOLIFY_URL/api/v1/servers" \
                  -H "Authorization: Bearer $API_TOKEN" |
                jq -r --arg name "$SERVER_NAME" '
                  .[] | select(.name==\$name) | .uuid
                ' | head -n 1
              ''',
              returnStdout: true
            ).trim()

            if (!serverUuid) {
              def knownServers = sh(
                script: '''
                  curl -s "$COOLIFY_URL/api/v1/servers" \
                    -H "Authorization: Bearer $API_TOKEN" |
                  jq -r '.[].name' | paste -sd ", " -
                ''',
                returnStdout: true
              ).trim()
              error "Could not find Coolify server UUID for ${params.SERVER_NAME}. Available Coolify servers: ${knownServers}"
            }

            env.SERVER_UUID = serverUuid
            echo "Coolify server name: ${params.SERVER_NAME}"
            echo "Coolify server UUID: ${env.SERVER_UUID}"
          }
        }
      }
    }

    stage('Resolve Existing Coolify Service') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        withCredentials([string(credentialsId: 'coolify-api-token', variable: 'API_TOKEN')]) {
          script {
            def fetchedUuid = sh(
              script: """
                curl -s "$COOLIFY_URL/api/v1/resources" \
                  -H "Authorization: Bearer $API_TOKEN" |
                jq -r --arg name "$SERVICE_NAME" '
                  .[] | select(.name==\$name and (.type=="service" or .type=="application")) | .uuid
                ' | head -n 1
              """,
              returnStdout: true
            ).trim()

            env.SERVICE_UUID = fetchedUuid
            if (env.SERVICE_UUID?.trim()) {
              echo "Coolify service UUID: ${env.SERVICE_UUID}"
            } else {
              echo "Coolify service not found. Jenkins will create it."
            }
          }
        }
      }
    }

    stage('Create Coolify Service If Missing') {
      when {
        allOf {
          expression { env.DEPLOY_ENABLED == 'true' }
          expression { !env.SERVICE_UUID?.trim() }
        }
      }
      steps {
        withCredentials([string(credentialsId: 'coolify-api-token', variable: 'API_TOKEN')]) {
          script {
            def createdUuid = sh(
              script: '''
                rendered_compose="$(mktemp)"
                trap 'rm -f "$rendered_compose"' EXIT

                export JDOGO_IMAGE="$DEPLOY_IMAGE"
                export JDOGO_RELEASE_ID="$IMAGE_TAG"
                export PUBLIC_DOMAIN="$PUBLIC_DOMAIN"
                set +x
                envsubst '${JDOGO_IMAGE} ${JDOGO_RELEASE_ID} ${PUBLIC_DOMAIN} ${SERVICE_NAME} ${ROUTER}' < "$WORKSPACE/$DEPLOY_COMPOSE_FILE" > "$rendered_compose"
                COMPOSE_B64=$(base64 -w 0 "$rendered_compose")

                PAYLOAD=$(jq -n \
                  --arg name "$SERVICE_NAME" \
                  --arg description "Managed by Jenkins for $SERVICE_NAME" \
                  --arg project_uuid "$PROJECT_UUID" \
                  --arg environment_uuid "$ENVIRONMENT_UUID" \
                  --arg server_uuid "$SERVER_UUID" \
                  --arg docker_compose_raw "$COMPOSE_B64" \
                  '{
                    name: $name,
                    description: $description,
                    project_uuid: $project_uuid,
                    environment_uuid: $environment_uuid,
                    server_uuid: $server_uuid,
                    docker_compose_raw: $docker_compose_raw,
                    instant_deploy: false
                  }')

                RESPONSE=$(curl -s -X POST "$COOLIFY_URL/api/v1/services" \
                  -H "Authorization: Bearer $API_TOKEN" \
                  -H "Content-Type: application/json" \
                  -d "$PAYLOAD")
                CREATED_UUID=$(printf '%s' "$RESPONSE" | jq -r '.uuid // empty')

                if [ -n "$CREATED_UUID" ]; then
                  printf '%s' "$CREATED_UUID"
                  exit 0
                fi

                echo "Coolify /services create failed. Response:"
                printf '%s\n' "$RESPONSE" >&2

                FALLBACK_RESPONSE=$(curl -s -X POST "$COOLIFY_URL/api/v1/applications/dockercompose" \
                  -H "Authorization: Bearer $API_TOKEN" \
                  -H "Content-Type: application/json" \
                  -d "$PAYLOAD")
                FALLBACK_UUID=$(printf '%s' "$FALLBACK_RESPONSE" | jq -r '.uuid // empty')

                if [ -n "$FALLBACK_UUID" ]; then
                  printf '%s' "$FALLBACK_UUID"
                  exit 0
                fi

                echo "Coolify /applications/dockercompose fallback failed. Response:"
                printf '%s\n' "$FALLBACK_RESPONSE" >&2
                exit 1
              ''',
              returnStdout: true
            ).trim()

            if (!createdUuid) {
              error "Failed to create Coolify service: ${env.SERVICE_NAME}"
            }

            env.SERVICE_UUID = createdUuid
            // Created from this release's compose a moment ago: the update below changes nothing, and that is fine
            env.SERVICE_CREATED = 'true'
            echo "Created Coolify service UUID: ${env.SERVICE_UUID}"
          }
        }
      }
    }

    stage('Deploy to Coolify') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        withCredentials([string(credentialsId: 'coolify-api-token', variable: 'API_TOKEN')]) {
          sh '''
            if [ -z "$SERVICE_UUID" ]; then
              echo "Missing SERVICE_UUID after resolution/create"
              exit 1
            fi

            rendered_compose="$(mktemp)"
            trap 'rm -f "$rendered_compose"' EXIT

            export JDOGO_IMAGE="$DEPLOY_IMAGE"
            export JDOGO_RELEASE_ID="$IMAGE_TAG"
            export PUBLIC_DOMAIN="$PUBLIC_DOMAIN"
            set +x
            envsubst '${JDOGO_IMAGE} ${JDOGO_RELEASE_ID} ${PUBLIC_DOMAIN} ${SERVICE_NAME} ${ROUTER}' < "$WORKSPACE/$DEPLOY_COMPOSE_FILE" > "$rendered_compose"
            COMPOSE_B64=$(base64 -w 0 "$rendered_compose")

            BEFORE_SERVICE_RESPONSE=$(mktemp)
            BEFORE_SERVICE_HTTP_CODE=$(curl -sS -o "$BEFORE_SERVICE_RESPONSE" -w "%{http_code}" "$COOLIFY_URL/api/v1/services/${SERVICE_UUID}" \
              -H "Authorization: Bearer $API_TOKEN")
            if [ "$BEFORE_SERVICE_HTTP_CODE" -lt 200 ] || [ "$BEFORE_SERVICE_HTTP_CODE" -ge 300 ]; then
              echo "Coolify pre-update verification failed with HTTP $BEFORE_SERVICE_HTTP_CODE"
              cat "$BEFORE_SERVICE_RESPONSE"
              rm -f "$BEFORE_SERVICE_RESPONSE"
              exit 1
            fi
            BEFORE_UPDATED_AT=$(jq -r '.updated_at // empty' "$BEFORE_SERVICE_RESPONSE" 2>/dev/null || true)
            rm -f "$BEFORE_SERVICE_RESPONSE"

            PAYLOAD=$(jq -n \
              --arg name "$SERVICE_NAME" \
              --arg description "Managed by Jenkins for $SERVICE_NAME" \
              --arg docker_compose_raw "$COMPOSE_B64" \
              '{
                name: $name,
                description: $description,
                docker_compose_raw: $docker_compose_raw
              }')

            UPDATE_RESPONSE=$(mktemp)
            UPDATE_HTTP_CODE=$(curl -sS -o "$UPDATE_RESPONSE" -w "%{http_code}" -X PATCH "$COOLIFY_URL/api/v1/services/${SERVICE_UUID}" \
              -H "Authorization: Bearer $API_TOKEN" \
              -H "Content-Type: application/json" \
              -d "$PAYLOAD")
            if [ "$UPDATE_HTTP_CODE" -lt 200 ] || [ "$UPDATE_HTTP_CODE" -ge 300 ]; then
              echo "Coolify update failed with HTTP $UPDATE_HTTP_CODE"
              cat "$UPDATE_RESPONSE"
              rm -f "$UPDATE_RESPONSE"
              exit 1
            fi

            rm -f "$UPDATE_RESPONSE"

            AFTER_UPDATED_AT=""
            for attempt in 1 2 3 4 5; do
              SERVICE_RESPONSE=$(mktemp)
              SERVICE_HTTP_CODE=$(curl -sS -o "$SERVICE_RESPONSE" -w "%{http_code}" "$COOLIFY_URL/api/v1/services/${SERVICE_UUID}" \
                -H "Authorization: Bearer $API_TOKEN")
              if [ "$SERVICE_HTTP_CODE" -lt 200 ] || [ "$SERVICE_HTTP_CODE" -ge 300 ]; then
                echo "Coolify service verification failed with HTTP $SERVICE_HTTP_CODE"
                cat "$SERVICE_RESPONSE"
                rm -f "$SERVICE_RESPONSE"
                exit 1
              fi
              AFTER_UPDATED_AT=$(jq -r '.updated_at // empty' "$SERVICE_RESPONSE" 2>/dev/null || true)
              if [ -z "$BEFORE_UPDATED_AT" ] || [ -z "$AFTER_UPDATED_AT" ] || [ "$AFTER_UPDATED_AT" != "$BEFORE_UPDATED_AT" ]; then
                rm -f "$SERVICE_RESPONSE"
                break
              fi
              rm -f "$SERVICE_RESPONSE"
              if [ "$attempt" -lt 5 ]; then
                sleep 2
              fi
            done

            # An unchanged service after the update means Coolify ignored it, except right after this run created it
            if [ "${SERVICE_CREATED:-}" != "true" ] && [ -n "$BEFORE_UPDATED_AT" ] && [ -n "$AFTER_UPDATED_AT" ] && [ "$AFTER_UPDATED_AT" = "$BEFORE_UPDATED_AT" ]; then
              echo "Coolify accepted the PATCH but the service state did not change."
              echo "Expected image: $DEPLOY_IMAGE"
              echo "Previous updated_at: $BEFORE_UPDATED_AT"
              echo "Current updated_at:  $AFTER_UPDATED_AT"
              exit 1
            fi

            if [ -z "$BEFORE_UPDATED_AT" ] || [ -z "$AFTER_UPDATED_AT" ]; then
              if [ "$DEBUG" = "true" ]; then
                echo "Coolify service update verification fell back to HTTP success only because updated_at is not exposed by this API token."
              fi
            elif [ "$DEBUG" = "true" ]; then
              echo "Coolify service updated_at changed from $BEFORE_UPDATED_AT to $AFTER_UPDATED_AT"
            fi

            DEPLOY_RESPONSE=$(mktemp)
            DEPLOY_HTTP_CODE=$(curl -sS -o "$DEPLOY_RESPONSE" -w "%{http_code}" -X POST "$COOLIFY_URL/api/v1/deploy?uuid=${SERVICE_UUID}&force=true" \
              -H "Authorization: Bearer $API_TOKEN")
            if [ "$DEPLOY_HTTP_CODE" -lt 200 ] || [ "$DEPLOY_HTTP_CODE" -ge 300 ]; then
              echo "Coolify deploy failed with HTTP $DEPLOY_HTTP_CODE"
              cat "$DEPLOY_RESPONSE"
              rm -f "$DEPLOY_RESPONSE"
              exit 1
            fi
            rm -f "$DEPLOY_RESPONSE"
          '''
        }
      }
    }

    stage('Verify Deployed Release') {
      when { expression { env.DEPLOY_ENABLED == 'true' } }
      steps {
        sh '''
          for attempt in $(seq 1 60); do
            live_release=$(curl -fsS "$PUBLIC_URL/api/health" 2>/dev/null | jq -r '.release // empty' 2>/dev/null || true)
            if [ "$live_release" = "$IMAGE_TAG" ]; then
              sleep 3
              curl -fsS "$PUBLIC_URL/" | jq -e '.service == "jdogo-playground-api"' >/dev/null
              curl -fsS -X POST -H 'Content-Type: application/json' \
                -d '{"data":[{"id":1,"name":"a"},{"id":2,"name":"b"}],"mode":"compact"}' \
                "$PUBLIC_URL/api/encode" | jq -e '.text' >/dev/null
              # The website origin may call the API from the browser; others may not
              ACAO=$(curl -fsS -o /dev/null -D - -H "Origin: $SITE_ORIGIN" "$PUBLIC_URL/api/compare/cases" | grep -i '^access-control-allow-origin:' | awk '{print $2}' | tr -d '\r')
              test "$ACAO" = "$SITE_ORIGIN"
              test "$(curl -s -o /dev/null -w '%{http_code}' -X OPTIONS -H "Origin: $SITE_ORIGIN" -H 'Access-Control-Request-Method: POST' "$PUBLIC_URL/api/encode")" = "204"
              code=$(curl -s -o /dev/null -w '%{http_code}' "http://api.${PUBLIC_DOMAIN}/api/health")
              test "$code" = "301" || test "$code" = "308"
              echo "Verified: $PUBLIC_URL serves release $live_release (API, CORS for $SITE_ORIGIN, HTTPS redirect)."
              exit 0
            fi
            sleep 5
          done
          echo "Deployment verification failed: $PUBLIC_URL did not report release $IMAGE_TAG."
          exit 1
        '''
      }
    }
  }

  post {
    always {
      sh '''
        docker run --rm -v "$HOST_WORKSPACE":/workspace "$ALPINE_IMAGE" \
          sh -c 'rm -rf /workspace/app.jar.sha256 /workspace/sonar-work' 2>/dev/null || true
        docker images "$REGISTRY/$IMAGE_NAME" --format '{{.Repository}}:{{.Tag}}' | \
          grep -v "^$FULL_IMAGE$" | grep -v ':latest$' | xargs -r docker image rm -f 2>/dev/null || true
        docker builder prune -af --filter "until=168h" 2>/dev/null || true
      '''
    }
    success { echo "SUCCESS - ${SERVICE_NAME} ${FULL_IMAGE} (deployed: ${env.DEPLOY_ENABLED})" }
    failure { echo "FAILED - ${SERVICE_NAME}" }
  }
}

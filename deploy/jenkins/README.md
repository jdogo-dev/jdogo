# Jenkins Job DSL for JDogo Repositories

This directory contains the Jenkins Job DSL script (`jobs.groovy`) that creates and manages the five Multibranch Pipeline jobs for the repositories under the `jdogo-dev` organization.

## Managed Pipelines

| Pipeline Name | Repository | Purpose | Release Behavior |
|---|---|---|---|
| `jdogo-playground` | `jdogo-dev/jdogo` | Builds reactor, runs tests, builds the API container, scans with Trivy/SBOM, deploys to Coolify (`https://api.jdogo.dev`) | Auto-deploys on `main` |
| `jdogo-website` | `jdogo-dev/jdogo-website` | Builds the Astro site, checks it, builds the nginx container, scans with Trivy/SBOM, deploys to Coolify (`https://jdogo.dev`) | Auto-deploys on `main` |
| `jdogo-java` | `jdogo-dev/jdogo-java` | Builds SDK, runs tests | None: GitHub Actions publishes (see below) |
| `jdogo-python` | `jdogo-dev/jdogo-python` | Builds wheel & sdist, runs tests | None: GitHub Actions publishes (see below) |
| `jdogo-js` | `jdogo-dev/jdogo-js` | Builds TypeScript, runs tests | None: GitHub Actions publishes (see below) |

## Required Jenkins Plugins

Ensure the following plugins are installed on the Jenkins controller:
- **Job DSL Plugin** (`job-dsl`)
- **Branch API Plugin** (`branch-api`)
- **GitHub Branch Source Plugin** (`github-branch-source`)
- **Pipeline: Multibranch** (`workflow-multibranch`)
- **Docker Pipeline** (`docker-workflow`)

## Required Credentials

Before running the seed job, ensure the following credentials are configured in Jenkins (**Manage Jenkins** > **Credentials** > **System** > **Global credentials**):

| Credential ID | Type | Used By | Description |
|---|---|---|---|
| `docker-registry-cred` | Username with password | `jdogo-playground`, `jdogo-website` | Credentials for pushing to your Docker container registry |
| `coolify-api-token` | Secret text | `jdogo-playground`, `jdogo-website` | Coolify API token for triggering deployments |
| `github-jdogo-dev` | Username with password | all (optional) | (Optional) GitHub token for private submodule checkout if repos are private |

## Publishing to PyPI, npm and Maven Central

Jenkins does not publish packages. Pushing a tag `vX.Y.Z` to an SDK repository runs that repository's `.github/workflows/release.yml`, which checks the tag against the package version, runs the tests and publishes:

| Repository | Registry | Authentication |
|---|---|---|
| `jdogo-python` | PyPI `jdogo` | Trusted Publishing (OIDC); publisher registered on pypi.org for workflow `release.yml` |
| `jdogo-js` | npm `jdogo` | Trusted publishing (OIDC); trusted publisher set on npmjs.com for workflow `release.yml` |
| `jdogo-java` | Maven Central `dev.jdogo` | Repository secrets `CENTRAL_USERNAME`, `CENTRAL_PASSWORD` (Central Portal user token), `GPG_PRIVATE_KEY`, `GPG_PASSPHRASE` |

Tag the three SDK repositories first, then this repository: its `release.yml` creates the GitHub release and pushes the container image. The full steps and the one-time registry setup are in [RELEASING.md](../../RELEASING.md).

## How to Load and Execute on Jenkins

1. In Jenkins, create a **Freestyle project** named `jdogo-seed`.
2. Under **Source Code Management**, select **Git**:
   - Repository URL: `https://github.com/jdogo-dev/jdogo.git`
   - Credentials: `github-jdogo-dev`
   - Branch: `main`
3. Under **Build Steps**, add **Process Job DSLs**:
   - Select **Look on Filesystem**.
   - DSL Scripts: `deploy/jenkins/jobs.groovy`
   - Action for removed jobs: **Delete** (or Ignore)
4. Click **Save** and click **Build Now**.
5. Once executed, the five multibranch jobs (`jdogo-playground`, `jdogo-website`, `jdogo-java`, `jdogo-python`, `jdogo-js`) will be created and trigger automatic branch and tag indexing.

## GitHub Actions Automated Server Deployment

When commits are pushed to `main` on GitHub, the workflow `.github/workflows/deploy.yml` can automatically trigger the Jenkins deployment pipeline on your server.

Configure the following in GitHub: **Repository Settings** > **Secrets and variables** > **Actions**:

### Secrets
| Secret Name | Required | Description | Example |
|---|---|---|---|
| `JENKINS_URL` | Yes | Public HTTPS URL of your Jenkins controller | `https://jenkins.example.com` |
| `JENKINS_USER` | Yes | Jenkins username or service account email | `admin@example.com` |
| `JENKINS_API_TOKEN` | Yes | Jenkins user API token (User Profile > Configure > API Token) | `11...` |

### Variables
| Variable Name | Required | Description | Default |
|---|---|---|---|
| `JENKINS_JOB_NAME` | No | Jenkins job or multibranch pipeline name | `jdogo-playground` |


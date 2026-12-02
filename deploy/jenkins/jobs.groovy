// deploy/jenkins/jobs.groovy
//
// Jenkins Job DSL defining the Multibranch Pipeline jobs for the jdogo-dev repositories.
//
// Credential IDs required by the Jenkinsfiles:
// ============================================
// All four jobs:
//   - github-jdogo-dev     : Username/Password. The repositories are private: a fine-grained GitHub
//                            token with Contents: read on all jdogo-dev repositories (username can be
//                            anything, e.g. x-access-token). Used to scan branches and tags, check out,
//                            and fetch the spec and SDK submodules.
//
// Repository 'jdogo' (job: jdogo-playground) and repository 'jdogo-website' (job: jdogo-website):
//   - docker-registry-cred : Username/Password for Docker container registry
//   - coolify-api-token    : Secret text containing the Coolify API token
//
// Deploy order when both change: jdogo-playground first (it creates the API at api.jdogo.dev),
// then jdogo-website (it replaces the old all-in-one service at jdogo.dev with the static frontend).
//
// The SDK jobs (jdogo-java, jdogo-python, jdogo-js) only build and test. Publishing to Maven Central,
// PyPI and npm is done by each SDK repository's .github/workflows/release.yml on a vX.Y.Z tag.
//
// Note: As specified, credentials are NOT defined or embedded in this script. They must be
// added to Jenkins under Manage Jenkins > Credentials > System > Global credentials.

def repos = [
    [
        name: 'jdogo-playground',
        repo: 'jdogo',
        desc: 'jdogo: build, test, scan and deploy the playground API at https://api.jdogo.dev via Coolify'
    ],
    [
        name: 'jdogo-website',
        repo: 'jdogo-website',
        desc: 'jdogo-website: build, test, scan and deploy https://jdogo.dev (website, docs and playground UI) via Coolify'
    ],
    [
        name: 'jdogo-java',
        repo: 'jdogo-java',
        desc: 'jdogo-java: build and test (GitHub Actions publishes releases to Maven Central)'
    ],
    [
        name: 'jdogo-python',
        repo: 'jdogo-python',
        desc: 'jdogo-python: test and build wheel and sdist (GitHub Actions publishes releases to PyPI)'
    ],
    [
        name: 'jdogo-js',
        repo: 'jdogo-js',
        desc: 'jdogo-js: test and build (GitHub Actions publishes releases to npm)'
    ]
]

repos.each { r ->
    multibranchPipelineJob(r.name) {
        description(r.desc)
        branchSources {
            branchSource {
                source {
                    github {
                        id("github-${r.repo}")
                        repoOwner('jdogo-dev')
                        repository(r.repo)
                        repositoryUrl("https://github.com/jdogo-dev/${r.repo}.git")
                        configuredByUrl(true)
                        credentialsId('github-jdogo-dev')
                        traits {
                            // Discover branches
                            gitHubBranchDiscovery {
                                strategyId(1) // Discover all branches
                            }
                            // Discover pull requests
                            gitHubPullRequestDiscovery {
                                strategyId(1) // Merged PR revision
                            }
                            // Discover release tags for tag-triggered builds
                            gitHubTagDiscovery()
                            // Clean workspace before checkout
                            cleanBeforeCheckoutTrait()
                            // Recursive submodules checkout
                            submoduleOptionTrait {
                                extension {
                                    disableSubmodules(false)
                                    recursiveSubmodules(true)
                                    trackingSubmodules(false)
                                    parentCredentials(true)
                                }
                            }
                        }
                    }
                }
                strategy {
                    defaultBranchPropertyStrategy {
                        props {
                            // Default branch indexing strategy
                        }
                    }
                }
            }
        }
        factory {
            workflowBranchProjectFactory {
                scriptPath('Jenkinsfile')
            }
        }
        orphanedItemStrategy {
            discardOldItems {
                numToKeep(20)
            }
        }
    }
}

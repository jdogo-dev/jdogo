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
// Repository 'jdogo' (job: jdogo-website):
//   - docker-registry-cred : Username/Password for registry.kernel-gate.cloud
//   - coolify-api-token    : Secret text containing the Coolify API token
//
// Repository 'jdogo-java' (job: jdogo-java):
//   - maven-central-token  : Username/Password (Sonatype Central Portal user token)
//   - gpg-signing-key      : Secret file (ASCII-armoured private key to sign artifacts)
//   - gpg-passphrase       : Secret text (passphrase for the signing key)
//
// Repository 'jdogo-python' (job: jdogo-python):
//   - pypi-api-token       : Secret text (PyPI API token scoped to the "jdogo" project)
//
// Repository 'jdogo-js' (job: jdogo-js):
//   - npm-publish-token    : Secret text (npm granular access token with publish rights on "jdogo")
//
// Note: As specified, credentials are NOT defined or embedded in this script. They must be
// added to Jenkins under Manage Jenkins > Credentials > System > Global credentials.

def repos = [
    [
        name: 'jdogo-website',
        repo: 'jdogo',
        desc: 'jdogo: build, test, scan and deploy https://jdogo.dev (website, docs and playground) on kernel-gate cloud via Coolify'
    ],
    [
        name: 'jdogo-java',
        repo: 'jdogo-java',
        desc: 'jdogo-java: build, test and (on a release tag, when asked) sign and publish to Maven Central as dev.jdogo'
    ],
    [
        name: 'jdogo-python',
        repo: 'jdogo-python',
        desc: 'jdogo-python: test, build and (on a release tag, when asked) publish wheel and sdist to PyPI'
    ],
    [
        name: 'jdogo-js',
        repo: 'jdogo-js',
        desc: 'jdogo-js: test, build and (on a release tag, when asked) publish package to npm'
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

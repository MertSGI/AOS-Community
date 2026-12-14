# Publishing

## GitHub release

The v0.1.0 release workflow builds and checks a source distribution and wheel after the tests pass, then creates the release at the exact commit for that run. Existing v0.1.0 releases are not replaced. Only the release job has repository-contents write permission.

## PyPI

The PyPI workflow is intentionally manual. It does not publish merely when a commit, tag or GitHub release is created. First, an authorized maintainer must configure a Trusted Publisher in their PyPI account.

For a new project, use PyPI's [pending Trusted Publisher setup](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/):

| Field | Value |
|---|---|
| Project name | aos-community |
| Owner | MertSGI |
| Repository | AOS-Community |
| Workflow filename | publish-pypi.yml |
| Environment | pypi |

Verify that the package name is available and the project belongs to the maintainer. Configure and protect the matching GitHub environment before publishing. Do not create or paste API tokens into this repository. After the GitHub release tag has been verified, manually run the "Publish v0.1.0 to PyPI" workflow on main. Only the isolated publishing job can request the short-lived publishing identity token.

Validate the package page and installation in a fresh environment after publishing. The existence of the workflow does not mean the package is available on PyPI.

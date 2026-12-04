"""Module used to deploy Fyyur application to Heroku."""

from shlex import quote

from fabric.api import abort, local, settings  # type: ignore[import-not-found]
from fabric.contrib.console import confirm  # type: ignore[import-not-found]

# prepare for deployment


def test() -> None:
    """Run the local test scripts and ask whether to continue if they fail."""
    with settings(warn_only=True):
        result = local(
            "python test_tasks.py -v && python test_users.py -v", capture=True
        )
    if result.failed and not confirm("Tests failed. Continue?"):
        abort("Aborted at user request.")


def commit() -> None:
    """Prompt for a commit message, stage changes and create a Git commit."""
    message = input("Enter a git commit message: ")
    local(f"git add . && git commit -am {quote(message)}")


def push() -> None:
    """Push the local master branch to origin."""
    local("git push origin master")


def prepare() -> None:
    """Run the local tests, commit changes and push to origin."""
    test()
    commit()
    push()


# deploy to heroku


def pull() -> None:
    """Pull changes from the master branch on origin."""
    local("git pull origin master")


def heroku() -> None:
    """Push the local master branch to Heroku."""
    local("git push heroku master")


def heroku_test() -> None:
    """Run the test scripts on Heroku."""
    local("heroku run python test_tasks.py -v && heroku run python test_users.py -v")


def deploy() -> None:
    """Pull changes, run local tests, commit, deploy to Heroku and run remote tests."""
    pull()
    test()
    commit()
    heroku()
    heroku_test()


# rollback


def rollback() -> None:
    """Roll back the Heroku application to its previous release."""
    local("heroku rollback")

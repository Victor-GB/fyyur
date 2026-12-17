"""Configure the Fyyur test environment."""

import os
from collections.abc import Iterator
from datetime import UTC, datetime

import pytest
from sqlalchemy import select
from sqlalchemy.engine import make_url

from models import Artist, Genre, Show, Venue, db


def pytest_configure() -> None:
    """Configure the test database before collecting tests."""
    test_url = os.getenv("TEST_DATABASE_URL")

    if not test_url:
        raise pytest.UsageError("TEST_DATABASE_URL is not configured.")

    if make_url(test_url).database != "fyyur_test":
        raise pytest.UsageError("Tests must use the fyyur_test database.")

    os.environ["DATABASE_URL"] = test_url


@pytest.fixture
def app_context() -> Iterator[None]:
    """Provide a Flask application context for each test."""
    from app import app

    with app.app_context():
        try:
            yield
        finally:
            db.session.rollback()


@pytest.fixture
def jazz(app_context: None) -> Genre:
    """Provide the existing Jazz genre to tests."""
    statement = select(Genre).where(Genre.name == "Jazz")
    return db.session.scalars(statement).one()


@pytest.fixture
def artist(app_context: None) -> Artist:
    """Provide a valid artist for database integration tests."""
    artist = Artist(
        name="Test Artist",
        city="Seattle",
        state="WA",
    )

    db.session.add(artist)
    db.session.flush()

    return artist


@pytest.fixture
def venue(app_context: None) -> Venue:
    """Provide a valid venue for database integration tests."""
    venue = Venue(name="Test Venue", city="Seattle", state="WA", address="123 Test St")

    db.session.add(venue)
    db.session.flush()

    return venue


@pytest.fixture
def show(artist: Artist, venue: Venue) -> Show:
    """Provide a valid Show for database integration tests."""
    show = Show(
        artist=artist, venue=venue, start_time=datetime(2035, 4, 1, 20, 0, tzinfo=UTC)
    )

    db.session.add(show)
    db.session.flush()

    return show

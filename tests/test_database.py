"""Integration tests for the Fyyur database."""

from datetime import timedelta, timezone

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DataError, IntegrityError

from models import Artist, Genre, Show, Venue, artist_genre, db, venue_genre


def test_database_name(app_context: None) -> None:
    """Verify that Flask connects to the dedicated test database."""
    database_name = db.session.scalar(text("SELECT current_database()"))

    assert database_name == "fyyur_test"


def test_artist_created(app_context: None) -> None:
    """Verify that PostgreSQL generates an ID when creating an artist and its seeking_venue attribute is set to False."""
    artist = Artist(
        name="Test Artist",
        city="Test City",
        state="TS",
        phone="123-456-7890",
        facebook_link="https://www.facebook.com/testartist",
    )
    db.session.add(artist)
    db.session.flush()

    assert artist.id is not None
    assert artist.seeking_venue is False


def test_venue_created(app_context: None) -> None:
    """Verify that PostgreSQL generates an ID when creating a venue and its seeking_talent attribute is set to False."""
    venue = Venue(
        name="Test Venue",
        city="Test City",
        state="TS",
        address="123 Test St",
        phone="123-456-7890",
        facebook_link="https://www.facebook.com/testvenue",
    )

    db.session.add(venue)
    db.session.flush()

    assert venue.id is not None
    assert venue.seeking_talent is False


@pytest.mark.parametrize("missing_field", ["name", "city", "state"])
def test_artist_required_fields(app_context: None, missing_field: str) -> None:
    """Verify that PostgreSQL rejects artists missing required fields."""
    fields = {
        "name": "Test Artist",
        "city": "Seattle",
        "state": "WA",
    }

    del fields[missing_field]

    artist = Artist(**fields)
    db.session.add(artist)

    with pytest.raises(IntegrityError, match=f'null value in column "{missing_field}"'):
        db.session.flush()


@pytest.mark.parametrize("missing_field", ["name", "city", "state", "address"])
def test_venue_required_fields(app_context: None, missing_field: str) -> None:
    """Verify that PostgreSQL rejects venues missing required fields."""
    fields = {
        "name": "Test Venue",
        "city": "Seattle",
        "state": "WA",
        "address": "123 Test St",
    }

    del fields[missing_field]

    venue = Venue(**fields)
    db.session.add(venue)

    with pytest.raises(IntegrityError, match=f'null value in column "{missing_field}"'):
        db.session.flush()


def test_genres_seeded(app_context: None) -> None:
    """Verify that the genre catalogue contains 19 entries including Jazz."""
    statement = db.select(Genre.name)
    genres = db.session.scalars(statement).all()

    assert len(genres) == 19
    assert "Jazz" in genres


def test_genre_name_unique(app_context: None) -> None:
    """Verify that PostgreSQL rejects genres with duplicate names."""
    genre1 = Genre(name="Jazz")
    db.session.add(genre1)

    with pytest.raises(IntegrityError, match="Genre_name_key"):
        db.session.flush()


def test_artist_genre_relationship(artist: Artist, jazz: Genre) -> None:
    """Verify that the artist and genre relationship works both ways."""
    artist.genres.append(jazz)

    db.session.flush()
    db.session.expire_all()

    assert jazz in artist.genres
    assert artist in jazz.artists


def test_venue_genre_relationship(venue: Venue, jazz: Genre) -> None:
    """Verify that the venue and genre relationship works both ways."""
    venue.genres.append(jazz)

    db.session.flush()
    db.session.expire_all()

    assert jazz in venue.genres
    assert venue in jazz.venues


def test_duplicate_artist_genre(artist: Artist, jazz: Genre) -> None:
    """Verify that PostgreSQL rejects duplicate artist-genre associations."""
    artist.genres.append(jazz)

    db.session.flush()

    duplicate = artist_genre.insert().values(
        artist_id=artist.id,
        genre_id=jazz.id,
    )

    with pytest.raises(IntegrityError, match="artist_genre_pkey"):
        db.session.execute(duplicate)


def test_duplicate_venue_genre(venue: Venue, jazz: Genre) -> None:
    """Verify that PostgreSQL rejects duplicate venue-genre associations."""
    venue.genres.append(jazz)

    db.session.flush()

    duplicate = venue_genre.insert().values(
        venue_id=venue.id,
        genre_id=jazz.id,
    )

    with pytest.raises(IntegrityError, match="venue_genre_pkey"):
        db.session.execute(duplicate)


def test_show_created(show: Show, artist: Artist, venue: Venue) -> None:
    """Verify that PostgreSQL stores a show with the correct references."""
    expected_start_time = show.start_time

    db.session.refresh(show)

    assert show.id is not None
    assert show.artist_id == artist.id
    assert show.venue_id == venue.id
    assert show.start_time == expected_start_time


def test_show_relationships(show: Show, artist: Artist, venue: Venue) -> None:
    """Verify that the show relationships work both ways."""
    db.session.expire_all()

    assert show in artist.shows
    assert show in venue.shows
    assert show.artist is artist
    assert show.venue is venue


@pytest.mark.parametrize("offset_hours", [0, 1, 2])
def test_duplicate_shows(show: Show, offset_hours: int) -> None:
    """Verify that PostgreSQL rejects duplicate shows."""
    target_timezone = timezone(timedelta(hours=offset_hours))
    duplicate = Show(
        artist_id=show.artist_id,
        venue_id=show.venue_id,
        start_time=show.start_time.astimezone(target_timezone),
    )

    db.session.add(duplicate)

    with pytest.raises(IntegrityError, match="uq_show_artist_venue_start_time"):
        db.session.flush()


@pytest.mark.parametrize("invalid_field", ["artist_id", "venue_id"])
def test_show_invalid_reference(show: Show, invalid_field: str) -> None:
    """Verify that PostgreSQL rejects shows with invalid foreign key references."""
    candidate = {
        "artist_id": show.artist_id,
        "venue_id": show.venue_id,
        "start_time": show.start_time,
    }
    candidate[invalid_field] = -1
    invalid_show = Show(**candidate)
    db.session.add(invalid_show)
    if invalid_field == "artist_id":
        match = "Show_artist_id_fkey"
    else:
        match = "Show_venue_id_fkey"
    with pytest.raises(IntegrityError, match=match):
        db.session.flush()


def test_duplicate_venue(venue: Venue) -> None:
    """Verify that PostgreSQL rejects duplicate venues."""
    duplicate = Venue(
        name=venue.name,
        city=venue.city,
        state=venue.state,
        address=venue.address,
    )
    db.session.add(duplicate)

    with pytest.raises(IntegrityError, match="uq_venue_name_city_state_address"):
        db.session.flush()


def test_artist_deletion_restricted(show: Show) -> None:
    """Verify that an artist with existing shows cannot be deleted."""
    db.session.delete(show.artist)

    with pytest.raises(IntegrityError, match="Show_artist_id_fkey"):
        db.session.flush()


def test_venue_deletion_restricted(show: Show) -> None:
    """Verify that a venue with existing shows cannot be deleted."""
    db.session.delete(show.venue)

    with pytest.raises(IntegrityError, match="Show_venue_id_fkey"):
        db.session.flush()


def test_rollback_after_constraint_violation(venue: Venue) -> None:
    """Verify that a constraint violation rolls back uncommitted changes."""
    duplicate = Venue(
        name=venue.name,
        city=venue.city,
        state=venue.state,
        address=venue.address,
    )
    db.session.add(duplicate)

    with pytest.raises(IntegrityError, match="uq_venue_name_city_state_address"):
        db.session.flush()

    db.session.rollback()
    venue_retrieved = db.session.get(Venue, venue.id)
    assert venue_retrieved is None


def test_artist_state_length(artist: Artist) -> None:
    """Verify that PostgreSQL rejects artist states exceeding two characters."""
    artist.state = "WAS"
    with pytest.raises(DataError, match="value too long for type character varying"):
        db.session.flush()


def test_venue_state_length(venue: Venue) -> None:
    """Verify that PostgreSQL rejects venue states exceeding two characters."""
    venue.state = "WAS"
    with pytest.raises(DataError, match="value too long for type character varying"):
        db.session.flush()


def test_artist_genre_cascade_delete(artist: Artist, jazz: Genre) -> None:
    """Verify that deleting an artist removes its genre associations."""
    # Associate the artist with Jazz.
    artist.genres.append(jazz)
    db.session.flush()

    # Define the query to retrieve the artist's genre ID.
    select_genre_id = db.select(artist_genre.c.genre_id).where(
        artist_genre.c.artist_id == artist.id
    )

    # Verify that the association exists before deletion.
    genre_id_before = db.session.scalar(select_genre_id)
    assert genre_id_before == jazz.id

    # Delete the artist directly to test PostgreSQL's cascade.
    delete_artist = db.delete(Artist).where(Artist.id == artist.id)
    db.session.execute(delete_artist)

    # Verify that PostgreSQL removed the association.
    genre_id_after = db.session.scalar(select_genre_id)
    assert genre_id_after is None


def test_venue_genre_cascade_delete(venue: Venue, jazz: Genre) -> None:
    """Verify that deleting a venue removes its genre associations."""
    # Associate the venue with Jazz.
    venue.genres.append(jazz)
    db.session.flush()

    # Define the query to retrieve the venue's genre ID.
    select_genre_id = db.select(venue_genre.c.genre_id).where(
        venue_genre.c.venue_id == venue.id
    )

    # Verify that the association exists before deletion.
    genre_id_before = db.session.scalar(select_genre_id)
    assert genre_id_before == jazz.id

    # Delete the venue directly to test PostgreSQL's cascade.
    delete_venue = db.delete(Venue).where(Venue.id == venue.id)
    db.session.execute(delete_venue)

    # Verify that PostgreSQL removed the association.
    genre_id_after = db.session.scalar(select_genre_id)
    assert genre_id_after is None


def test_venue_deletion_without_shows(venue: Venue) -> None:
    """Verify that a venue without associated shows can be deleted."""
    db.session.delete(venue)
    db.session.flush()

    venue_retrieved = db.session.get(Venue, venue.id)
    assert venue_retrieved is None

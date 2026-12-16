"""Define the database models for the Fyyur."""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

artist_genre = db.Table(
    "artist_genre",
    db.Column("artist_id", db.Integer, db.ForeignKey("Artist.id"), primary_key=True),
    db.Column("genre_id", db.Integer, db.ForeignKey("Genre.id"), primary_key=True),
)

venue_genre = db.Table(
    "venue_genre",
    db.Column("venue_id", db.Integer, db.ForeignKey("Venue.id"), primary_key=True),
    db.Column("genre_id", db.Integer, db.ForeignKey("Genre.id"), primary_key=True),
)


class Venue(db.Model):  # type: ignore[name-defined]
    """Table for storing venue details."""

    __tablename__ = "Venue"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String)
    city = db.Column(db.String(120))
    state = db.Column(db.String(120))
    address = db.Column(db.String(120))
    phone = db.Column(db.String(120))
    image_link = db.Column(db.String(500))
    facebook_link = db.Column(db.String(120))
    website_link = db.Column(db.String(500))
    seeking_talent = db.Column(db.Boolean, nullable=False, server_default=db.false())
    seeking_description = db.Column(db.Text)
    genres = db.relationship("Genre", secondary=venue_genre, back_populates="venues")

    # TODO: implement any missing fields, as a database migration using Flask-Migrate


class Artist(db.Model):  # type: ignore[name-defined]
    """Table for storing artist details."""

    __tablename__ = "Artist"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String)
    city = db.Column(db.String(120))
    state = db.Column(db.String(120))
    phone = db.Column(db.String(120))
    image_link = db.Column(db.String(500))
    facebook_link = db.Column(db.String(120))
    website_link = db.Column(db.String(500))
    seeking_venue = db.Column(db.Boolean, nullable=False, server_default=db.false())
    seeking_description = db.Column(db.Text)
    genres = db.relationship("Genre", secondary=artist_genre, back_populates="artists")

    # TODO: implement any missing fields, as a database migration using Flask-Migrate


class Genre(db.Model):  # type: ignore[name-defined]
    """Table for storing genre details."""

    __tablename__ = "Genre"

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    name = db.Column(db.String(120), nullable=False, unique=True)
    venues = db.relationship("Venue", secondary=venue_genre, back_populates="genres")
    artists = db.relationship("Artist", secondary=artist_genre, back_populates="genres")

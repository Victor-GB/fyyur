"""Define the database models for the Fyyur."""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

artist_genre = db.Table(
    "artist_genre",
    db.Column(
        "artist_id",
        db.Integer,
        db.ForeignKey("Artist.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column("genre_id", db.Integer, db.ForeignKey("Genre.id"), primary_key=True),
)

venue_genre = db.Table(
    "venue_genre",
    db.Column(
        "venue_id",
        db.Integer,
        db.ForeignKey("Venue.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column("genre_id", db.Integer, db.ForeignKey("Genre.id"), primary_key=True),
)


class Venue(db.Model):  # type: ignore[name-defined]
    """Table for storing venue details."""

    __tablename__ = "Venue"

    __table_args__ = (
        db.UniqueConstraint(
            "name", "city", "state", "address", name="uq_venue_name_city_state_address"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    city = db.Column(db.String(120), nullable=False)
    state = db.Column(db.String(2), nullable=False)
    address = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(120))
    image_link = db.Column(db.String(500))
    facebook_link = db.Column(db.String(500))
    website_link = db.Column(db.String(500))
    seeking_talent = db.Column(db.Boolean, nullable=False, server_default=db.false())
    seeking_description = db.Column(db.Text)
    genres = db.relationship("Genre", secondary=venue_genre, back_populates="venues")
    shows = db.relationship("Show", back_populates="venue", passive_deletes="all")

    # TODO: implement any missing fields, as a database migration using Flask-Migrate


class Artist(db.Model):  # type: ignore[name-defined]
    """Table for storing artist details."""

    __tablename__ = "Artist"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    city = db.Column(db.String(120), nullable=False)
    state = db.Column(db.String(2), nullable=False)
    phone = db.Column(db.String(120))
    image_link = db.Column(db.String(500))
    facebook_link = db.Column(db.String(500))
    website_link = db.Column(db.String(500))
    seeking_venue = db.Column(db.Boolean, nullable=False, server_default=db.false())
    seeking_description = db.Column(db.Text)
    genres = db.relationship("Genre", secondary=artist_genre, back_populates="artists")
    shows = db.relationship("Show", back_populates="artist", passive_deletes="all")

    # TODO: implement any missing fields, as a database migration using Flask-Migrate


class Genre(db.Model):  # type: ignore[name-defined]
    """Table for storing genre details."""

    __tablename__ = "Genre"

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    name = db.Column(db.String(120), nullable=False, unique=True)
    venues = db.relationship("Venue", secondary=venue_genre, back_populates="genres")
    artists = db.relationship("Artist", secondary=artist_genre, back_populates="genres")


class Show(db.Model):  # type: ignore[name-defined]
    """Table for storing show details."""

    __tablename__ = "Show"

    __table_args__ = (
        db.UniqueConstraint(
            "artist_id",
            "venue_id",
            "start_time",
            name="uq_show_artist_venue_start_time",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    artist_id = db.Column(
        db.Integer, db.ForeignKey("Artist.id", ondelete="RESTRICT"), nullable=False
    )
    venue_id = db.Column(
        db.Integer, db.ForeignKey("Venue.id", ondelete="RESTRICT"), nullable=False
    )
    start_time = db.Column(db.DateTime(timezone=True), nullable=False)
    artist = db.relationship("Artist", back_populates="shows")
    venue = db.relationship("Venue", back_populates="shows")

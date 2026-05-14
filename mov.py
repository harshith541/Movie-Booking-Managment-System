
import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from PIL import Image
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from datetime import datetime

# ---------------- APP CONFIG ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

app = ctk.CTk()
app.title("Golden Cinema Premium")
app.geometry("1200x700")

# ---------------- COLORS ----------------
BG = "#080705"
CARD = "#171610"
GREEN = "#27AE60"
TEXT = "#F5F5F5"
RED = "#E74C3C"
YELLOW = "#F1C40F"

app.configure(fg_color=BG)

# ---------------- DATABASE ----------------
conn = sqlite3.connect("cinema.db")
cursor = conn.cursor()



cursor.execute("""
CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    genre TEXT,
    rating REAL,
    booked INTEGER,
    available INTEGER,
    show_time TEXT,
    poster TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_name TEXT,
    seat_no TEXT,
    amount INTEGER,
    booking_date TEXT
)
""")
conn.commit()

# ---------------- SAMPLE MOVIES ----------------
# ---------------- SAMPLE MOVIES ----------------

cursor.execute("SELECT COUNT(*) FROM movies")

count = cursor.fetchone()[0]

if count == 0:

    movies = [

        ("KGF", "Action", 8.9, 5, 20, "10:00 AM", "kgf.jpg"),

        ("Leo", "Action", 8.4, 4, 15, "1:00 PM", "leo.jpg"),

        ("Kantara", "Drama", 9.1, 6, 18, "6:00 PM", "kantara.jpg")

    ]

    cursor.executemany(
        """
        INSERT INTO movies
        (name, genre, rating, booked, available, show_time, poster)
        VALUES(?,?,?,?,?,?,?)
        """,
        movies
    )

    conn.commit()

# ---------------- FUNCTIONS ----------------

def load_movies(search="", genre="All"):

    query = "SELECT * FROM movies WHERE 1=1"

    params = []

    if search:
        query += " AND name LIKE ?"
        params.append(f"%{search}%")

    if genre != "All":
        query += " AND genre=?"
        params.append(genre)

    cursor.execute(query, params)

    return cursor.fetchall()

def refresh_stats():

    data = load_movies()

    total_movies = len(data)
    total_booked = sum(movie[4] or 0 for movie in data)
    total_available = sum(movie[5] or 0 for movie in data)

    stats_values[0].configure(text=str(total_movies))
    stats_values[1].configure(text=str(total_booked))
    stats_values[2].configure(text=str(total_available))


def book_ticket(movie_id):

    cursor.execute(
        "SELECT booked, available FROM movies WHERE id=?",
        (movie_id,)
    )

    data = cursor.fetchone()

    if data[1] <= 0:
        messagebox.showerror("Error", "No Seats Available")
        return

    booked = data[0] + 1
    available = data[1] - 1

    cursor.execute(
        "UPDATE movies SET booked=?, available=? WHERE id=?",
        (booked, available, movie_id)
    )

    conn.commit()

    refresh_movies()
    refresh_stats()


def save_booking(movie_name, seat_no, amount):

    date = datetime.now().strftime("%d-%m-%Y %H:%M")

    cursor.execute(
        "INSERT INTO bookings(movie_name,seat_no,amount,booking_date) VALUES(?,?,?,?)",
        (movie_name, seat_no, amount, date)
    )

    conn.commit()


def payment_window(movie_id, seat_no):

    payment = ctk.CTkToplevel(app)
    payment.geometry("500x550")
    payment.title("Payment")

    cursor.execute(
        "SELECT name, genre FROM movies WHERE id=?",
        (movie_id,)
    )

    movie = cursor.fetchone()

    movie_name = movie[0]
    genre = movie[1]

    # PRICE BASED ON SEAT

    if seat_no.startswith("A"):
        seat_price = 120

    elif seat_no.startswith("B"):
        seat_price = 180

    else:
        seat_price = 250

    # GENRE EXTRA

    extra = 0

    if genre.lower() == "action":
        extra = 80

    elif genre.lower() == "drama":
        extra = 40

    elif genre.lower() == "comedy":
        extra = 20

    total = seat_price + extra
    gst = int(total * 0.18)
    final = total + gst

    title = ctk.CTkLabel(
        payment,
        text="Payment Summary",
        font=("Arial", 28, "bold"),
        text_color=GREEN
    )

    title.pack(pady=20)

    text = f'''
Movie : {movie_name}

Genre : {genre}

Seat : {seat_no}

Seat Price : ₹{seat_price}

Genre Extra : ₹{extra}

GST : ₹{gst}

Total Amount : ₹{final}
'''

    label = ctk.CTkLabel(
        payment,
        text=text,
        font=("Arial", 18),
        justify="left"
    )

    label.pack(pady=20)

    methods = ctk.CTkFrame(payment, fg_color="transparent")
    methods.pack(pady=20)

    for method in ["GPay", "PhonePe", "Paytm"]:

        btn = ctk.CTkButton(
            methods,
            text=method,
            width=100,
            fg_color="#222",
            hover_color=GREEN
        )

        btn.pack(side="left", padx=10)

    def pay_now():

        save_booking(movie_name, seat_no, final)

        book_ticket(movie_id)

        messagebox.showinfo(
            "Success",
            "Payment Successful"
        )

        payment.destroy()

    ctk.CTkButton(
        payment,
        text="Pay Now",
        height=45,
        fg_color=GREEN,
        hover_color="#2ECC71",
        text_color="black",
        font=("Arial", 18, "bold"),
        command=pay_now
    ).pack(pady=20)


def seat_selection(movie_id):

    window = ctk.CTkToplevel(app)
    window.geometry("700x600")
    window.title("Seat Selection")

    title = ctk.CTkLabel(
        window,
        text="Select Your Seat",
        font=("Arial", 30, "bold"),
        text_color=GREEN
    )

    title.pack(pady=20)

    screen = ctk.CTkLabel(
        window,
        text="SCREEN",
        width=500,
        height=40,
        fg_color="#DDD",
        text_color="black",
        corner_radius=10,
        font=("Arial", 20, "bold")
    )

    screen.pack(pady=20)

    seats_frame = ctk.CTkFrame(window, fg_color="transparent")
    seats_frame.pack(pady=20)

    for row in ['A', 'B', 'C']:

        row_frame = ctk.CTkFrame(seats_frame, fg_color="transparent")
        row_frame.pack(pady=10)

        for col in range(1, 9):

            seat = f"{row}{col}"

            color = GREEN

            if row == 'A':
                color = "#16A085"

            elif row == 'B':
                color = "#2980B9"

            else:
                color = "#8E44AD"

            btn = ctk.CTkButton(
                row_frame,
                text=seat,
                width=65,
                height=45,
                corner_radius=12,
                fg_color=color,
                hover_color=YELLOW,
                text_color="white",
                command=lambda s=seat: payment_window(movie_id, s)
            )

            btn.pack(side="left", padx=6)


def booking_history():

    history = ctk.CTkToplevel(app)
    history.geometry("1000x600")
    history.title("Booking History")

    title = ctk.CTkLabel(
        history,
        text="Booking History",
        font=("Arial", 30, "bold"),
        text_color=GREEN
    )

    title.pack(pady=20)

    scroll = ctk.CTkScrollableFrame(history)
    scroll.pack(fill="both", expand=True, padx=20, pady=20)

    cursor.execute("SELECT * FROM bookings")

    data = cursor.fetchall()

    for booking in data:

        card = ctk.CTkFrame(
            scroll,
            fg_color=CARD,
            corner_radius=15
        )

        card.pack(fill="x", pady=10)

        txt = f'''
🎬 Movie : {booking[1]}
💺 Seat : {booking[2]}
💰 Amount : ₹{booking[3]}
📅 Date : {booking[4]}
'''

        label = ctk.CTkLabel(
            card,
            text=txt,
            font=("Arial", 16),
            justify="left"
        )

        label.pack(anchor="w", padx=20, pady=15)


def open_analytics():

    analytics = ctk.CTkToplevel(app)
    analytics.geometry("1000x700")
    analytics.title("Analytics")

    title = ctk.CTkLabel(
        analytics,
        text="Cinema Analytics",
        font=("Arial", 32, "bold"),
        text_color=GREEN
    )

    title.pack(pady=20)

    movies = load_movies()

    genres = {}

    for movie in movies:

        genre = movie[2]
        booked = movie[4]

        genres[genre] = genres.get(genre, 0) + booked

    fig, ax = plt.subplots(figsize=(7, 5))

    ax.pie(
        genres.values(),
        labels=genres.keys(),
        autopct='%1.1f%%'
    )

    ax.set_title("Bookings By Genre")

    canvas = FigureCanvasTkAgg(fig, master=analytics)

    canvas.draw()

    canvas.get_tk_widget().pack(pady=20)

# ---------------- ADD MOVIE ----------------

def open_add_movie():

    add = ctk.CTkToplevel(app)

    add.title("Add Movie")

    add.geometry("450x600")

    ctk.CTkLabel(
        add,
        text="Add New Movie",
        font=("Arial", 28, "bold"),
        text_color=GREEN
    ).pack(pady=20)

    # MOVIE NAME

    name_entry = ctk.CTkEntry(
        add,
        placeholder_text="Movie Name",
        width=300,
        height=40
    )

    name_entry.pack(pady=10)

    # GENRE

    genre_entry = ctk.CTkEntry(
        add,
        placeholder_text="Genre",
        width=300,
        height=40
    )

    genre_entry.pack(pady=10)

    # RATING

    rating_entry = ctk.CTkEntry(
        add,
        placeholder_text="Rating",
        width=300,
        height=40
    )

    rating_entry.pack(pady=10)

    # AVAILABLE

    available_entry = ctk.CTkEntry(
        add,
        placeholder_text="Available Seats",
        width=300,
        height=40
    )

    available_entry.pack(pady=10)

    # SHOW TIME

    time_entry = ctk.CTkEntry(
        add,
        placeholder_text="Show Time",
        width=300,
        height=40
    )

    time_entry.pack(pady=10)

    # POSTER

    poster_entry = ctk.CTkEntry(
        add,
        placeholder_text="Poster Image Name (example: leo.jpg)",
        width=300,
        height=40
    )

    poster_entry.pack(pady=10)

    def save_movie():

        name = name_entry.get()

        genre = genre_entry.get()

        rating = float(rating_entry.get())

        available = int(available_entry.get())

        show_time = time_entry.get()

        poster = poster_entry.get()

        cursor.execute(
            '''
            INSERT INTO movies
            (name, genre, rating, booked, available, show_time, poster)
            VALUES(?,?,?,?,?,?,?)
            ''',
            (
                name,
                genre,
                rating,
                0,
                available,
                show_time,
                poster
            )
        )

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Movie Added Successfully"
        )

        refresh_movies()

        refresh_stats()

        add.destroy()

    ctk.CTkButton(
        add,
        text="Add Movie",
        fg_color=GREEN,
        hover_color="#2ECC71",
        text_color="black",
        height=45,
        command=save_movie
    ).pack(pady=20)

# ---------------- BOOK MOVIE ----------------

def open_movie_booking():

    booking = ctk.CTkToplevel(app)

    booking.title("Book Ticket")

    booking.geometry("700x600")

    title = ctk.CTkLabel(
        booking,
        text="Select Movie",
        font=("Arial", 30, "bold"),
        text_color=GREEN
    )

    title.pack(pady=20)

    movies = load_movies()

    scroll = ctk.CTkScrollableFrame(booking)

    scroll.pack(fill="both", expand=True, padx=20, pady=20)

    for movie in movies:

        movie_id = movie[0]

        name = movie[1]

        genre = movie[2]

        show_time = movie[6]

        frame = ctk.CTkFrame(
            scroll,
            fg_color=CARD,
            corner_radius=15
        )

        frame.pack(fill="x", pady=10)

        text = f"{name} | {genre} | {show_time}"

        label = ctk.CTkLabel(
            frame,
            text=text,
            font=("Arial", 18)
        )

        label.pack(side="left", padx=20, pady=15)

        btn = ctk.CTkButton(
            frame,
            text="Book",
            fg_color=GREEN,
            text_color="black",
            command=lambda id=movie_id: seat_selection(id)
        )

        btn.pack(side="right", padx=20)

# ---------------- DELETE MOVIE ----------------

def delete_movie(movie_id):

    cursor.execute(
        "DELETE FROM movies WHERE id=?",
        (movie_id,)
    )

    conn.commit()

    messagebox.showinfo(
        "Deleted",
        "Movie Deleted Successfully"
    )

    refresh_movies()

    refresh_stats()

# ---------------- VIEW MOVIES ----------------

def view_movies():

    view = ctk.CTkToplevel(app)

    view.title("View Movies")

    view.geometry("900x600")

    title = ctk.CTkLabel(
        view,
        text="All Movies",
        font=("Arial", 30, "bold"),
        text_color=GREEN
    )

    title.pack(pady=20)

    scroll = ctk.CTkScrollableFrame(view)

    scroll.pack(fill="both", expand=True, padx=20, pady=20)

    movies = load_movies()

    for movie in movies:

        movie_id = movie[0]

        name = movie[1]

        genre = movie[2]

        show = movie[6]

        frame = ctk.CTkFrame(
            scroll,
            fg_color=CARD,
            corner_radius=15
        )

        frame.pack(fill="x", pady=10)

        text = f"{name} | {genre} | {show}"

        label = ctk.CTkLabel(
            frame,
            text=text,
            font=("Arial", 18)
        )

        label.pack(side="left", padx=20, pady=15)

        delete_btn = ctk.CTkButton(
            frame,
            text="Delete",
            fg_color=RED,
            hover_color="#C0392B",
            command=lambda id=movie_id: delete_movie(id)
        )

        delete_btn.pack(side="right", padx=20)


def refresh_movies(search="", genre="All"):

    for widget in movie_frame.winfo_children():
        widget.destroy()

    title = ctk.CTkLabel(
        movie_frame,
        text="Now Showing",
        font=("Times New Roman", 34, "bold"),
        text_color=GREEN
    )

    title.pack(pady=20)

    movies = load_movies(search, genre)

    container = ctk.CTkScrollableFrame(
        movie_frame,
        fg_color="transparent"
    )

    container.pack(fill="both", expand=True, padx=10, pady=10)

    row_frame = None

    for index, movie in enumerate(movies):

        if index % 3 == 0:

            row_frame = ctk.CTkFrame(
                container,
                fg_color="transparent"
            )

            row_frame.pack(fill="x", pady=15)

        movie_id = movie[0]
        name = movie[1]
        genre = movie[2]
        rating = movie[3] if len(movie) > 3 else 0
        booked = movie[4] if len(movie) > 4 else 0
        available = movie[5] if len(movie) > 5 else 0
        show_time = movie[6] if len(movie) > 6 else "N/A"
        poster_path = movie[7] if len(movie) > 7 else ""

        card = ctk.CTkFrame(
            row_frame,
            width=350,
            height=520,
            corner_radius=20,
            fg_color="#121212",
            border_width=2,
            border_color=GREEN
        )

        card.pack(side="left", padx=15)
        card.pack_propagate(False)

        try:

            img = ctk.CTkImage(
                light_image=Image.open(poster_path),
                dark_image=Image.open(poster_path),
                size=(220, 300)
            )

            poster_label = ctk.CTkLabel(
                card,
                image=img,
                text=""
            )

            poster_label.pack(pady=10)

        except Exception as e:

            print(e)

            no_img = ctk.CTkLabel(
                card,
                text="No Image",
                width=220,
                height=300
            )

            no_img.pack(pady=10)

        info = f'''
{name}

⭐ {rating}/10

🎬 {genre}

🕒 {show_time}

🎟 Available : {available}
'''

        label = ctk.CTkLabel(
            card,
            text=info,
            font=("Arial", 18),
            justify="left"
        )

        label.pack(pady=10)

        btn = ctk.CTkButton(
            card,
            text="🎟 Book Now",
            fg_color=GREEN,
            hover_color="#2ECC71",
            text_color="black",
            font=("Arial", 18, "bold"),
            height=45,
            corner_radius=15,
            command=lambda id=movie_id: seat_selection(id)
        )

        btn.pack(pady=15)


def search_movies(event=None):

    search = search_entry.get()
    genre = genre_var.get()

    refresh_movies(search, genre)


# ---------------- SIDEBAR ----------------
sidebar = ctk.CTkFrame(
    app,
    width=230,
    fg_color="#101010"
)

sidebar.pack(side="left", fill="y")

logo = ctk.CTkLabel(
    sidebar,
    text="🎬",
    font=("Arial", 60)
)

logo.pack(pady=20)

name = ctk.CTkLabel(
    sidebar,
    text="GOLDEN\nCINEMA",
    font=("Arial", 28, "bold"),
    text_color=GREEN
)

name.pack(pady=10)

buttons = [
    ("➕ Add Movie", open_add_movie),
    ("🎬 View Movies", view_movies),
    ("🎟 Book Ticket", open_movie_booking),
    ("📊 Analytics", open_analytics),
    ("🧾 Booking History", booking_history)
]

for text, cmd in buttons:

    btn = ctk.CTkButton(
        sidebar,
        text=text,
        height=45,
        corner_radius=15,
        fg_color=CARD,
        hover_color=GREEN,
        text_color=TEXT,
        font=("Arial", 16, "bold"),
        command=cmd
    )

    btn.pack(fill="x", padx=20, pady=10)

# ---------------- MAIN AREA ----------------
main = ctk.CTkFrame(app, fg_color=BG)
main.pack(side="right", fill="both", expand=True)

# ---------------- HEADER ----------------
header = ctk.CTkFrame(main, fg_color="#0F0F0F", height=80)
header.pack(fill="x", padx=20, pady=20)

heading = ctk.CTkLabel(
    header,
    text="Cinema Dashboard",
    font=("Times New Roman", 34, "bold"),
    text_color=GREEN
)

heading.pack(side="left", padx=20)

search_entry = ctk.CTkEntry(
    header,
    placeholder_text="Search Movies...",
    width=250,
    height=40,
    corner_radius=15
)

search_entry.pack(side="right", padx=20)
search_entry.bind("<KeyRelease>", search_movies)

# ---------------- FILTER ----------------
filter_frame = ctk.CTkFrame(main, fg_color="transparent")
filter_frame.pack(fill="x", padx=20)

genre_var = ctk.StringVar(value="All")

options = ctk.CTkOptionMenu(
    filter_frame,
    values=["All", "Action", "Drama", "Comedy"],
    variable=genre_var,
    command=lambda x: search_movies(),
    width=200,
    height=40
)

options.pack(side="left")

# ---------------- STATS ----------------
stats_frame = ctk.CTkFrame(main, fg_color="transparent")
stats_frame.pack(fill="x", padx=20, pady=10)

movies = load_movies()

stats = [
    ("Movies", len(movies)),
    ("Booked", sum(movie[4] or 0 for movie in movies)),
    ("Available", sum(movie[5] or 0 for movie in movies))
]

stats_values = []

for title, value in stats:

    card = ctk.CTkFrame(
        stats_frame,
        fg_color=CARD,
        corner_radius=20,
        height=130
    )

    card.pack(side="left", expand=True, fill="both", padx=10)

    number = ctk.CTkLabel(
        card,
        text=str(value),
        font=("Arial", 40, "bold"),
        text_color=GREEN
    )

    number.pack(pady=(20, 5))

    stats_values.append(number)

    text = ctk.CTkLabel(
        card,
        text=title,
        font=("Arial", 18)
    )

    text.pack()

# ---------------- MOVIE AREA ----------------
movie_frame = ctk.CTkFrame(
    main,
    fg_color=CARD,
    corner_radius=20
)

movie_frame.pack(fill="both", expand=True, padx=20, pady=20)

refresh_movies()
refresh_stats()

app.mainloop()

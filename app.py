from flask import Flask, render_template, request, redirect, url_for, session 
from urllib.parse import quote_plus
from routes.auth import auth
from db import get_db_connection
from body_scan import analyze_body_photo
from recommendation_engine import get_recommendations
from look_payload import build_look_payload
import tempfile
import os
import base64

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=r"C:\StyleSphere\Frontend\templates",
    static_folder=r"C:\StyleSphere\Frontend\static"
)
print("TEMPLATE SEARCH PATH:", app.jinja_loader.searchpath)
print(
    "DASHBOARD EXISTS:",
    os.path.exists(
        os.path.join(
            app.jinja_loader.searchpath[0],
            "dashboard.html"
        )
    )
)

app.secret_key = "stylesphere_secret_key"

app.register_blueprint(auth)


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # check admin account first
        cursor.execute(
            """
            select *
            from admin
            where email = %s
            and password = %s
            """,
            (email, password)
        )

        admin = cursor.fetchone()

        if admin:
            session["admin_id"] = admin["Admin_ID"]
            session["admin_name"] = admin["Name"]

            cursor.close()
            connection.close()

            return redirect(url_for("admin_dashboard"))

        # check normal user account
        cursor.execute(
            """
            select *
            from user
            where Email = %s
            and Password = %s
            """,
            (email, password)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user:
            session["user_id"] = user["User_ID"]
            session["user_name"] = user["Name"]

            return redirect(url_for("style_profile"))

        return render_template(
            "login.html",
            error="Invalid email or password"
        )

    return render_template("login.html")

@app.route("/style-profile", methods=["GET", "POST"])
def style_profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        gender = request.form.get("gender")
        preferred_fit = request.form.get("preferred_fit")
        height = request.form.get("height")
        weight = request.form.get("weight")
        body_type = request.form.get("body_type")

        skin_tone = request.form.get("skin_tone")
        undertone = request.form.get("undertone")

        favourite_colours = request.form.getlist("favourite_colours")
        preferred_styles = request.form.getlist("preferred_styles")

        budget = request.form.get("budget")

        favourite_colours = ", ".join(favourite_colours)
        preferred_styles = ", ".join(preferred_styles)

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO style_profile
            (
                user_id,
                gender,
                height,
                weight,
                body_type,
                preferred_fit,
                skin_tone,
                undertone,
                favourite_colours,
                preferred_styles,
                budget
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                session["user_id"],
                gender,
                height,
                weight,
                body_type,
                preferred_fit,
                skin_tone,
                undertone,
                favourite_colours,
                preferred_styles,
                budget
            )
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("dashboard"))

    return render_template("style_profile.html")

@app.route("/body-scan", methods=["POST"])
def body_scan():

    if "body_scan_image" not in request.files:
        return {
            "success": False,
            "message": "No image was uploaded."
        }, 400

    image = request.files["body_scan_image"]

    if image.filename == "":
        return {
            "success": False,
            "message": "Please select an image."
        }, 400

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".jpg"
        ) as temp_file:

            image.save(temp_file.name)
            temp_path = temp_file.name

        result = analyze_body_photo(temp_path)

        return result

    except Exception as error:

        print("Body Scan Error:", error)

        return {
            "success": False,
            "message": "Something went wrong while analyzing the photo."
        }, 500

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM style_profile
        WHERE user_id = %s
        ORDER BY profile_id DESC
    """

    cursor.execute(
        query,
        (session["user_id"],)
    )

    profiles = cursor.fetchall()

    cursor.close()
    connection.close()

    if not profiles:
        return redirect(url_for("style_profile"))

    profile = profiles[0]

    return render_template(
        "dashboard.html",
        profile=profile
    )
@app.route("/ai-stylist", methods=["GET", "POST"])
def ai_stylist():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        select *
        from style_profile
        where user_id = %s
        order by profile_id desc
    """

    cursor.execute(
        query,
        (session["user_id"],)
    )

    profiles = cursor.fetchall()

    cursor.close()
    connection.close()

    if not profiles:
        return redirect(url_for("style_profile"))

    profile = profiles[0]

    looks = None

    selected_occasion = ""
    selected_mood = ""
    user_request = ""

    if request.method == "POST":

        selected_occasion = request.form.get(
            "occasion",
            ""
        )

        selected_mood = request.form.get(
            "mood",
            ""
        )

        user_request = request.form.get(
            "request_text",
            ""
        ).strip()

        try:

            connection = get_db_connection()

            recommendations = get_recommendations(
                connection,
                profile,
                selected_occasion,
                selected_mood,
                user_request
            )

            connection.close()

            looks = []

            for index, recommendation in enumerate(
                recommendations,
                start=1
            ):

                top = recommendation.get("top")
                bottom = recommendation.get("bottom")
                one_piece = recommendation.get("one_piece")
                traditional_dress = recommendation.get(
                    "traditional_dress"
                )
                shoes = recommendation.get("shoes")

                accessories_list = recommendation.get(
                    "accessories",
                    []
                )

                outfit_items = []

                if one_piece:

                    outfit_items.append(
                        one_piece["name"]
                    )

                elif traditional_dress:

                    outfit_items.append(
                        traditional_dress["name"]
                    )

                else:

                    if top:
                        outfit_items.append(
                            top["name"]
                        )

                    if bottom:
                        outfit_items.append(
                            bottom["name"]
                        )

                # ------------------------------------------------
                # ACCESSORIES
                # ------------------------------------------------

                accessory_names = []

                for accessory_item in accessories_list:

                    if accessory_item:

                        accessory_name = (
                            accessory_item.get("name")
                        )

                        if accessory_name:

                            accessory_names.append(
                                accessory_name
                            )

                if accessory_names:

                    accessories_text = ", ".join(
                        accessory_names
                    )

                else:

                    accessories_text = (
                        "Minimal accessories"
                    )

                # ------------------------------------------------
                # LOOK DATA
                # ------------------------------------------------
                looks = []

                for index, recommendation in enumerate(
                    recommendations,
                    start=1
            ):
                    look = build_look_payload(
                        recommendation,
                        index,
                        profile,
                        selected_occasion,
                        selected_mood
                    )

                    looks.append(look)
        except Exception as error:

            print(
                "AI Stylist Error:",
                error
            )

            looks = None

    return render_template(
        "ai_stylist.html",
        profile=profile,
        looks=looks,
        selected_occasion=selected_occasion,
        selected_mood=selected_mood,
        user_request=user_request
    )
@app.route("/look-details")
def look_details():
    return render_template("look_details.html")
@app.route("/submit-look-review", methods=["POST"])
def submit_look_review():

    if "user_id" not in session:
        return {
            "success": False,
            "message": "Please login first."
        }, 401

    data = request.get_json()

    look_key = data.get("look_key", "").strip()
    rating = data.get("rating")
    review_text = data.get("review_text", "").strip()

    if not look_key:
        return {
            "success": False,
            "message": "Look information is missing."
        }, 400

    if not rating or int(rating) < 1 or int(rating) > 5:
        return {
            "success": False,
            "message": "Please select a rating between 1 and 5."
        }, 400

    if not review_text:
        return {
            "success": False,
            "message": "Please write a review."
        }, 400

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO review
        (
            user_id,
            look_key,
            rating,
            review_text
        )
        VALUES (%s, %s, %s, %s)
        """,
        (
            session["user_id"],
            look_key,
            int(rating),
            review_text
        )
    )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "success": True,
        "message": "Review submitted successfully."
    }    
@app.route("/shop-this-look")
def shop_this_look():

    return render_template("shop_this_look.html")    


@app.route("/shop/<int:item_id>")
def shop_product(item_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # get the selected style item
    cursor.execute(
        """
        select
            item_id,
            name,
            gender,
            item_type,
            image,
            item_price
        from style_item
        where item_id = %s
        """,
        (item_id,)
    )

    item = cursor.fetchone()

    if not item:
        cursor.close()
        connection.close()
        return "Product not found", 404

    # get shopping links for this item
    cursor.execute(
        """
        select
            platform,
            shopping_url,
            availability
        from product_links
        where item_id = %s
        order by link_id
        """,
        (item_id,)
    )

    links = cursor.fetchall()

    cursor.close()
    connection.close()

    # send item + links to product details page
    return render_template(
        "shop_product.html",
        item=item,
        links=links
    )
    
@app.route("/wishlist/toggle/<int:item_id>", methods=["POST"])
def toggle_wishlist(item_id):

    if "user_id" not in session:
        return {
            "success": False,
            "message": "Please login first."
        }, 401

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    user_id = session["user_id"]

    # Check if product is already saved
    cursor.execute(
        """
        select wishlist_id
        from wishlist
        where user_id = %s
        and product_id = %s
        """,
        (user_id, item_id)
    )

    existing = cursor.fetchone()

    if existing:

        # Remove from wishlist
        cursor.execute(
            """
            delete from wishlist
            where wishlist_id = %s
            """,
            (existing["wishlist_id"],)
        )

        saved = False

    else:

        # Add to wishlist
        cursor.execute(
            """
            insert into wishlist
            (user_id, product_id)
            values (%s, %s)
            """,
            (user_id, item_id)
        )

        saved = True

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "success": True,
        "saved": saved
    } 
@app.route("/wishlist")
def wishlist():
    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        select
            si.item_id,
            si.name,
            si.item_type,
            si.image,
            si.shopping_url
        from wishlist w
        join style_item si
            on w.product_id = si.item_id
        where w.user_id = %s
        order by w.wishlist_id desc
        """,
        (session["user_id"],)
    )

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "wishlist.html",
        products=products
    )
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            select *
            from admin
            where email = %s
            and password = %s
        """

        cursor.execute(query, (email, password))
        admin = cursor.fetchone()

        cursor.close()
        connection.close()

        if admin:
            session["admin_id"] = admin["Admin_ID"]
            session["admin_name"] = admin["Name"]

            return redirect(url_for("admin_dashboard"))

        return render_template(
            "admin_login.html",
            error="Invalid admin email or password."
        )

    return render_template("admin_login.html")    
@app.route("/admin-dashboard")
def admin_dashboard():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # total products
    cursor.execute("""
        select count(*) as total_products
        from style_item
    """)
    total_products = cursor.fetchone()["total_products"]

    # total users
    cursor.execute("""
        select count(*) as total_users
        from `user`
    """)
    total_users = cursor.fetchone()["total_users"]

    # total wishlist items
    cursor.execute("""
        select count(*) as total_wishlist
        from wishlist
    """)
    total_wishlist = cursor.fetchone()["total_wishlist"]

    # total reviews
    cursor.execute("""
        select count(*) as total_reviews
        from review
    """)
    total_reviews = cursor.fetchone()["total_reviews"]

    cursor.close()
    connection.close()

    return render_template(
        "admin_dashboard.html",
        admin_name=session.get("admin_name", "Admin"),
        total_products=total_products,
        total_users=total_users,
        total_wishlist=total_wishlist,
        total_reviews=total_reviews
    ) 
@app.route("/admin-products")
def admin_products():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        select
            item_id,
            gender,
            item_type,
            name,
            style,
            occasion,
            mood,
            body_type,
            preferred_fit,
            colour_family,
            budget,
            image,
            source_outfit_id,
            item_price,
            shopping_url
        from style_item
        order by item_id desc
    """)

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "admin_products.html",
        products=products
    )
@app.route("/admin-trending")
def admin_trending():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        select
            item_id as Product_ID,
            name as Name,
            item_type as Category,
            style as Style,
            occasion as Occasion,
            item_price as Price,
            image as Image,
            trending as Trending,
            new_arrival as NewArrival
        from style_item
        order by item_id desc
    """)

    products = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "admin_trending.html",
        products=products
    )
@app.route("/admin-analytics")
def admin_analytics():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # total products
    cursor.execute("""
        select count(*) as total_products
        from style_item
    """)
    total_products = cursor.fetchone()["total_products"]

    # total users
    cursor.execute("""
        select count(*) as total_users
        from `user`
    """)
    total_users = cursor.fetchone()["total_users"]

    # wishlist items
    cursor.execute("""
        select count(*) as total_wishlist
        from wishlist
    """)
    total_wishlist = cursor.fetchone()["total_wishlist"]

    # reviews
    cursor.execute("""
        select count(*) as total_reviews
        from review
    """)
    total_reviews = cursor.fetchone()["total_reviews"]

    # trending products
    cursor.execute("""
        select count(*) as trending_products
        from style_item
        where trending = 1
    """)
    trending_products = cursor.fetchone()["trending_products"]

    # new arrivals
    cursor.execute("""
        select count(*) as new_arrivals
        from style_item
        where new_arrival = 1
    """)
    new_arrivals = cursor.fetchone()["new_arrivals"]

    # products by type
    cursor.execute("""
        select
            coalesce(item_type, 'Other') as item_type,
            count(*) as total
        from style_item
        group by item_type
        order by total desc
    """)
    product_types = cursor.fetchall()

    # review ratings
    cursor.execute("""
        select
            rating,
            count(*) as total
        from review
        where rating is not null
        group by rating
        order by rating
    """)
    rating_data = cursor.fetchall()

    # average rating
    cursor.execute("""
        select coalesce(avg(rating), 0) as average_rating
        from review
        where rating is not null
    """)
    average_rating = cursor.fetchone()["average_rating"]

    cursor.close()
    connection.close()

    return render_template(
        "admin_analytics.html",
        total_products=total_products,
        total_users=total_users,
        total_wishlist=total_wishlist,
        total_reviews=total_reviews,
        trending_products=trending_products,
        new_arrivals=new_arrivals,
        product_types=product_types,
        rating_data=rating_data,
        average_rating=round(float(average_rating), 2)
    )
@app.route("/admin-reviews")
def admin_reviews():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        select
            r.review_id,
            r.rating,
            r.review_text,
            r.look_key,
            u.Name as user_name,
            u.Email as user_email
        from review r
        join `user` u
            on r.user_id = u.User_ID
        order by r.review_id desc
    """)

    reviews = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "admin_reviews.html",
        reviews=reviews
    )        
@app.route("/admin-products/add-page")
def admin_add_product_page():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    return render_template("admin_product_add.html")

@app.route("/admin-products/add", methods=["POST"])
def admin_add_product():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    form = request.form

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        insert into style_item
        (
            gender,
            item_type,
            name,
            style,
            occasion,
            mood,
            body_type,
            preferred_fit,
            colour_family,
            budget,
            image,
            source_outfit_id,
            item_price,
            shopping_url
        )
        values
        (
            %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s
        )
    """

    values = (
        form.get("gender"),
        form.get("item_type"),
        form.get("name"),
        form.get("style"),
        form.get("occasion"),
        form.get("mood"),
        form.get("body_type"),
        form.get("preferred_fit"),
        form.get("colour_family"),
        form.get("budget") or None,
        form.get("image"),
        form.get("source_outfit_id") or None,
        form.get("item_price") or None,
        form.get("shopping_url")
    )

    cursor.execute(query, values)

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("admin_products"))


@app.route("/admin-products/edit/<int:item_id>", methods=["GET", "POST"])
def admin_edit_product(item_id):
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        form = request.form

        query = """
            update style_item
            set
                gender = %s,
                item_type = %s,
                name = %s,
                style = %s,
                occasion = %s,
                mood = %s,
                body_type = %s,
                preferred_fit = %s,
                colour_family = %s,
                budget = %s,
                image = %s,
                source_outfit_id = %s,
                item_price = %s,
                shopping_url = %s
            where item_id = %s
        """

        values = (
            form.get("gender"),
            form.get("item_type"),
            form.get("name"),
            form.get("style"),
            form.get("occasion"),
            form.get("mood"),
            form.get("body_type"),
            form.get("preferred_fit"),
            form.get("colour_family"),
            form.get("budget") or None,
            form.get("image"),
            form.get("source_outfit_id") or None,
            form.get("item_price") or None,
            form.get("shopping_url"),
            item_id
        )

        cursor.execute(query, values)

        connection.commit()
        cursor.close()
        connection.close()

        return redirect(url_for("admin_products"))

    cursor.execute(
        """
        select *
        from style_item
        where item_id = %s
        """,
        (item_id,)
    )

    product = cursor.fetchone()

    cursor.close()
    connection.close()

    if not product:
        return "Product not found", 404

    return render_template(
        "admin_product_edit.html",
        product=product
    )


@app.route("/admin-products/delete/<int:item_id>", methods=["POST"])
def admin_delete_product(item_id):
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor()

    # remove wishlist entries first because wishlist
    # references style_item
    cursor.execute(
        """
        delete from wishlist
        where product_id = %s
        """,
        (item_id,)
    )

    cursor.execute(
        """
        delete from style_item
        where item_id = %s
        """,
        (item_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("admin_products"))     

@app.route("/admin-trending/update/<int:product_id>", methods=["POST"])
def update_admin_trending(product_id):
    if "admin_id" not in session:
        return redirect(url_for("login"))

    trending = 1 if request.form.get("trending") == "1" else 0
    new_arrival = 1 if request.form.get("new_arrival") == "1" else 0

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        update style_item
        set
            trending = %s,
            new_arrival = %s
        where item_id = %s
    """, (trending, new_arrival, product_id))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("admin_trending"))    
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))  
@app.route("/admin-logout")
def admin_logout():
    session.pop("admin_id", None)
    session.pop("admin_name", None)
    return redirect(url_for("admin_login"))    
if __name__ == "__main__":
    app.run(debug=True)
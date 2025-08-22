from flask import Flask, render_template, request, redirect, url_for, session
import requests

app = Flask(__name__)
app.secret_key = "SOME_RANDOM_SECRET_KEY"  # Replace with a secure key

# Hard-coded user credentials & roles
USERS = {
    "admin": {
        "password": "admin123",
        "role": "super_admin"
    },
    "user-edvenswa": {
        "password": "Edvenswatech@2025",
        "role": "user"
    },
    "super-edvenswa": {
        "password": "Edvenswatech@2025",
        "role": "super_admin"
    }
}

#KIBANA_URL = "http://localhost:5601"  # or your private IP address
KIBANA_URL = "http://kibana:5601"  # 'kibana' matches the service name in docker-compose

@app.route("/kibana/<path:subpath>")
def kibana_proxy(subpath):
    # Build the new URL
    url = f"{KIBANA_URL}/{subpath}"
    
    # Forward the request to Kibana
    resp = requests.request(
        method=request.method,
        url=url,
        params=request.args,
        headers={key: value for key, value in request.headers if key != 'Host'},
        data=request.get_data(),
        cookies=request.cookies,
        allow_redirects=False
    )
    
    # Return Kibana's response
    excluded_headers = ['content-encoding', 'transfer-encoding', 'connection']
    headers = [(name, value) for (name, value) in resp.raw.headers.items() if name.lower() not in excluded_headers]
    response = Response(resp.content, resp.status_code, headers)
    return response

@app.route("/", methods=["GET"])
def home():
    # If already logged in, go to dashboard. Otherwise, go to login page.
    if "username" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        # Validate credentials
        if username in USERS and USERS[username]["password"] == password:
            session["username"] = username
            session["role"] = USERS[username]["role"]
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid username or password")

    # For GET requests, show the login page
    return render_template("login.html")

@app.route("/dashboard", methods=["GET"])
def dashboard():
    # Check if user is logged in
    if "username" not in session:
        return redirect(url_for("login"))

    # Get the role from session
    role = session.get("role")

    # Determine which iframes to show based on role
    if role == "super_admin":
        # App Monitoring iframe
        app_monitoring_iframe = """
            <iframe 
              src="https://kibana.edvenswatech.com/app/dashboards#/view/ac548d32-bf69-4c26-b035-72d0196b5501?embed=true&_g=()&show-top-menu=true&show-query-input=true&show-time-filter=true"
              width="100%" 
              height="1000"
            ></iframe>
        """
        # Server Monitoring iframe
        server_monitoring_iframe = """
            <iframe 
              src="https://kibana.edvenswatech.com/app/dashboards#/view/e9ff2365-24de-42a3-9768-4a4e0651684b?embed=true&_g=(refreshInterval%3A(pause%3A!t%2Cvalue%3A60000)%2Ctime%3A(from%3Anow-24h%2Fh%2Cto%3Anow))&show-top-menu=true&show-query-input=true&show-time-filter=true"
              width="100%" 
              height="1000"
            ></iframe>
        """
        return render_template("dashboard.html", 
                             username=session["username"], 
                             role=role, 
                             app_monitoring_iframe=app_monitoring_iframe,
                             server_monitoring_iframe=server_monitoring_iframe)
    else:
        # Kibana iframes for regular users
        app_monitoring_iframe = """
            <iframe 
              src="https://kibana.edvenswatech.com/app/dashboards#/view/ac548d32-bf69-4c26-b035-72d0196b5501?embed=true&_g=()&show-query-input=true&show-time-filter=true"
              width="100%" 
              height="1000"
            ></iframe>
        """
        server_monitoring_iframe = """
            <iframe 
              src="https://kibana.edvenswatech.com/app/dashboards#/view/e9ff2365-24de-42a3-9768-4a4e0651684b?embed=true&_g=(refreshInterval%3A(pause%3A!t%2Cvalue%3A60000)%2Ctime%3A(from%3Anow-24h%2Fh%2Cto%3Anow))&show-query-input=true&show-time-filter=true"
              width="100%" 
              height="1000"
            ></iframe>
        """
        return render_template("dashboard.html", 
                             username=session["username"], 
                             role=role, 
                             app_monitoring_iframe=app_monitoring_iframe,
                             server_monitoring_iframe=server_monitoring_iframe)

@app.route("/logout", methods=["GET"])
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)

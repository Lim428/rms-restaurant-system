# RMS - Restaurant Management System

RMS is a Streamlit-based Restaurant Management System that allows customers, waiters, chefs, and administrators to use one shared web application. It supports menu browsing, ordering, payment tracking, kitchen order management, table service, feedback, staff login, and basic sales analytics.

The application is designed to run as a website through Streamlit. It can be used locally on one computer, shared with other devices on the same Wi-Fi network, or deployed online with Streamlit Community Cloud.

## Features

### Customer

- Enter as a customer using name and optional table number
- Browse menu items by category
- View dish details and food images
- Customize orders such as spice level, sugar level, allergies, and notes
- Add dishes to order
- Track current order status
- Make payment
- Submit feedback and ratings
- Call waiter or request water
- Mobile-friendly page navigation

### Waiter

- View customer assistance requests
- Manage table layout and table status
- Track ready-to-serve orders
- Mark orders as served
- View active orders
- View payment history

### Chef

- View kitchen order queue
- Mark orders as cooking
- Mark orders as ready
- Track order preparation status

### Admin

- Manage menu items
- Upload food images
- Manage staff accounts
- Change or reset staff passwords
- View orders, payments, feedback, and analytics
- Monitor sales and menu performance

## Tech Stack

- Python
- Streamlit
- Pandas
- Plotly
- deep-translator
- JSON file storage

## Project Structure

```text
HD/
  main.py
  requirements.txt
  README.md
  data/
    assistance.json
    chefs.json
    customers.json
    feedback.json
    menu.json
    orders.json
    payments.json
    seating.json
    users.json
    waiters.json
    uploads/
  modules/
    auth.py
    customer_ui.py
    models.py
    receipt.py
    restaurant.py
    storage.py
    translation.py
    ui_theme.py
    waiter_sections.py
  pages/
    1_Customer.py
    2_Waiter.py
    3_Chef.py
    4_Admin.py
```

Note: The actual page filenames may contain emoji characters. Do not rename them unless you also update the `st.switch_page(...)` paths in the code.

## Requirements

Install Python 3.10 or newer.

Install the required Python packages:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file should contain:

```txt
streamlit
pandas
plotly
deep-translator
```

## Run Locally

Open a terminal or PowerShell inside the project folder:

```powershell
cd "C:\Users\user\OneDrive\Documents\HD"
streamlit run main.py
```

Then open the local website:

```text
http://localhost:8501
```

## Use From Phone or Another Device on Same Wi-Fi

Run the app with network access enabled:

```powershell
cd "C:\Users\user\OneDrive\Documents\HD"
streamlit run main.py --server.address 0.0.0.0 --server.port 8501
```

Important: Do not open `http://0.0.0.0:8501` in the browser. That address is only used by the server to listen on all network interfaces.

On the computer that is running the app, find the IPv4 address:

```powershell
ipconfig
```

Look for a Wi-Fi IPv4 address such as:

```text
192.168.1.23
```

On a phone or another computer connected to the same Wi-Fi, open:

```text
http://192.168.1.23:8501
```

Replace `192.168.1.23` with your actual IPv4 address.

## Deploy as a Real Website

The easiest deployment option is Streamlit Community Cloud.

### 1. Prepare the Project

Make sure the project includes:

```text
main.py
requirements.txt
pages/
modules/
data/
```

Do not upload unnecessary cache files such as:

```text
__pycache__/
*.pyc
```

### 2. Fix Image Paths Before Deployment

Cloud servers cannot access local Windows paths such as:

```text
C:\Users\user\Documents\Code\CppCode\HD\data\uploads\burger.jpg
```

Use relative paths instead:

```text
data/uploads/burger.jpg
data/uploads/Spaghetti_2.jpg
data/uploads/salad.jpg
data/uploads/a.jpg
data/uploads/cake.jpg
```

Check `data/menu.json` and make sure menu image paths do not depend on your local `C:` drive.

### 3. Upload to GitHub

Create a GitHub repository, then upload:

```text
main.py
requirements.txt
README.md
pages/
modules/
data/
```

### 4. Deploy on Streamlit Community Cloud

1. Go to `https://share.streamlit.io`
2. Sign in with GitHub
3. Create a new app
4. Select your repository
5. Set the main file path to:

```text
main.py
```

6. Click Deploy

After deployment, Streamlit will provide a public URL similar to:

```text
https://your-app-name.streamlit.app
```

Anyone with the link can open the website from a phone, computer, or tablet.

## Demo Login

Customer login does not require a password. A customer only needs to enter a name and optional table number.

The demo data may include these staff accounts:

| Role | Email | Password |
| --- | --- | --- |
| Admin | abc@admin.com | abc |
| Chef | abc@chef.com | abc |
| Waiter | abc@waiter.com | abc |

Before deploying publicly, change all demo passwords from the Admin page.

## Mobile Navigation

On small phone screens, Streamlit may automatically collapse the sidebar. This project includes a main-page navigation menu on the Customer page so mobile users can still switch between:

- Order Menu
- Payment
- Current Orders
- Feedback

If the phone cannot see the left sidebar, use the navigation buttons below the Customer Portal header.

## Data Storage

This project currently stores data in JSON files inside the `data/` folder:

- orders
- customers
- payments
- menu
- feedback
- staff users
- seating
- assistance requests

This is suitable for a demo, school project, prototype, or small local test.

For a real production restaurant website, replace JSON storage with a database such as:

- PostgreSQL
- Supabase
- Firebase
- MySQL

JSON files are not ideal for many users writing data at the same time.

## Common Problems

### Browser cannot open `0.0.0.0:8501`

Use this on the same computer:

```text
http://localhost:8501
```

Use this on another device:

```text
http://YOUR-COMPUTER-IP:8501
```

### Phone cannot access the app

Check these items:

- The phone and computer are connected to the same Wi-Fi
- The Streamlit command is still running
- The URL uses the computer IPv4 address
- Windows Firewall allows Python or Streamlit network access
- The port is `8501`

### Images do not show after deployment

Check `data/menu.json`. Image paths should use relative paths such as:

```text
data/uploads/burger.jpg
```

Do not use local Windows paths beginning with `C:\`.

### ModuleNotFoundError

Install dependencies:

```bash
pip install -r requirements.txt
```

If deploying online, make sure `requirements.txt` is uploaded to GitHub.

### Port 8501 is already in use

Run Streamlit on another port:

```powershell
streamlit run main.py --server.port 8502
```

Then open:

```text
http://localhost:8502
```

## Security Notes

- Change demo passwords before public deployment
- Do not publish private customer data
- Do not store real payment information in JSON files
- Use a real database for production use
- Use environment variables or Streamlit secrets for private keys

## License

This project is intended for educational and demonstration purposes. Add a license file if you plan to publish or distribute it.

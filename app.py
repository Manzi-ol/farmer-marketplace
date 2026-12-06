"""Umuhinzi Market - Farmers list produce; buyers order directly"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row

SPEC = {'title': 'Umuhinzi Market', 'subtitle': 'Farmers list produce; buyers order directly', 'tables': {'farmers': {'label': 'Farmers', 'display': 'name', 'columns': {'name': {'label': 'Farmer', 'type': 'text', 'required': True}, 'district': {'label': 'District', 'type': 'text', 'required': True}, 'phone': {'label': 'Phone', 'type': 'text'}, 'verified': {'label': 'Verified', 'type': 'select', 'options': ['yes', 'no']}}}, 'produce': {'label': 'Produce', 'display': 'name', 'columns': {'farmer_id': {'label': 'Farmer', 'type': 'relation', 'relation': 'farmers', 'display': 'name'}, 'name': {'label': 'Produce', 'type': 'text', 'required': True}, 'price': {'label': 'Price', 'type': 'money', 'required': True}, 'unit': {'label': 'Unit', 'type': 'select', 'options': ['kg', 'bunch', 'litre', 'bag']}, 'qty': {'label': 'Available', 'type': 'integer', 'required': True}}}, 'orders': {'label': 'Orders', 'display': 'buyer', 'columns': {'produce_id': {'label': 'Produce', 'type': 'relation', 'relation': 'produce', 'display': 'name'}, 'buyer': {'label': 'Buyer', 'type': 'text', 'required': True}, 'qty': {'label': 'Qty', 'type': 'integer'}, 'total': {'label': 'Total', 'type': 'money'}, 'status': {'label': 'Status', 'type': 'select', 'options': ['new', 'confirmed', 'delivered']}, 'created': {'label': 'Created', 'type': 'date'}}}}, 'stats': [{'label': 'Farmers', 'sql': 'SELECT COUNT(*) FROM farmers'}, {'label': 'Listings', 'sql': 'SELECT COUNT(*) FROM produce'}, {'label': 'Order value', 'sql': 'SELECT COALESCE(SUM(total),0) FROM orders', 'money': True}], 'seed': {'farmers': [{'name': 'Aline Mukamana', 'district': 'Musanze', 'phone': '0788000011', 'verified': 'yes'}, {'name': 'Eric Habimana', 'district': 'Huye', 'phone': '0788000012', 'verified': 'yes'}, {'name': 'Claudine Uwase', 'district': 'Kirehe', 'phone': '0788000013', 'verified': 'no'}], 'produce': [{'farmer_id': 1, 'name': 'Irish potatoes', 'price': 450, 'unit': 'kg', 'qty': 300}, {'farmer_id': 2, 'name': 'Avocado', 'price': 1200, 'unit': 'bunch', 'qty': 60}, {'farmer_id': 3, 'name': 'Tomatoes', 'price': 700, 'unit': 'kg', 'qty': 120}, {'farmer_id': 1, 'name': 'Maize flour', 'price': 900, 'unit': 'kg', 'qty': 80}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    @app.route("/market")
    def market():
        items = query("SELECT produce.*, farmers.name AS farmer, farmers.district FROM produce "
                      "JOIN farmers ON farmers.id = produce.farmer_id ORDER BY produce.id")
        body = "<div class='grid'>"
        for p in items:
            body += ("<div class='card'><h2>%s</h2><p class='muted'>%s - %s</p>"
                     "<p><strong>%s RWF / %s</strong></p><p>%d available</p>"
                     "<form method='post' action='/order/%d'><input name='buyer' placeholder='Your name' required>"
                     "<input name='qty' type='number' min='1' max='%d' value='1' style='margin-top:8px'>"
                     "<button class='btn' type='submit' style='margin-top:8px'%s>Order</button></form></div>") % (
                kit.esc(p["name"]), kit.esc(p["farmer"]), kit.esc(p["district"]), kit.money(p["price"]),
                kit.esc(p["unit"]), p["qty"], p["id"], p["qty"], "" if p["qty"] > 0 else " disabled")
        body += "</div>"
        return page("Market", body, "Buy directly from the farmer. No middleman.")


    @app.route("/order/<int:pid>", methods=["POST"])
    def order(pid):
        produce = get_row("produce", pid)
        if not produce:
            return page("Not found", "<p>Listing not found.</p>"), 404
        buyer = request.form.get("buyer", "").strip()
        try:
            qty = int(request.form.get("qty", "0"))
        except ValueError:
            qty = 0
        if not buyer:
            flash("Please enter your name.", "error")
        elif qty <= 0:
            flash("Quantity must be positive.", "error")
        elif qty > produce["qty"]:
            flash("Only %d available." % produce["qty"], "error")
        else:
            total = qty * produce["price"]
            insert("orders", {"produce_id": pid, "buyer": buyer, "qty": qty, "total": total,
                              "status": "new", "created": kit.today_iso()})
            execute("UPDATE produce SET qty = qty - ? WHERE id = ?", (qty, pid))
            flash("Order placed for %s RWF." % kit.money(total), "success")
        return redirect("/market")


    @app.route("/farmers/<int:fid>")
    def farmer(fid):
        farmer = get_row("farmers", fid)
        if not farmer:
            return page("Not found", "<p>Farmer not found.</p>"), 404
        items = query("SELECT * FROM produce WHERE farmer_id = ?", (fid,))
        body = "<div class='card'><p>%s - %s</p><p>%s</p></div>" % (
            kit.esc(farmer["name"]), kit.esc(farmer["district"]), kit.esc(farmer["phone"] or ""))
        body += "<table><thead><tr><th>Produce</th><th>Price</th><th>Available</th></tr></thead><tbody>"
        for p in items:
            body += "<tr><td>%s</td><td>%s</td><td>%d</td></tr>" % (kit.esc(p["name"]), kit.money(p["price"]), p["qty"])
        body += "</tbody></table>"
        return page(farmer["name"], body, "Farmer profile")
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)

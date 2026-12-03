from flask import Flask, abort, redirect, render_template, request, url_for

import database_connector as db

app = Flask(__name__)

STATUSES = {'new': 'Нове', 'in_progress': 'В роботі', 'done': 'Завершене'}
PRIORITIES = {'low': 'Низький', 'normal': 'Звичайний', 'high': 'Високий'}


def read_form():
    data = {
        'title': request.form.get('title', '').strip(),
        'description': request.form.get('description', '').strip(),
        'status': request.form.get('status', 'new'),
        'priority': request.form.get('priority', 'normal'),
    }
    if not data['title']:
        abort(400, 'Назва не може бути порожньою')
    if data['status'] not in STATUSES or data['priority'] not in PRIORITIES:
        abort(400, 'Невідомий статус або пріоритет')
    return data


@app.route('/')
def index():
    return render_template('index.html', items=db.get_all_items(),
                           statuses=STATUSES, priorities=PRIORITIES)


@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        db.insert_item(read_form())
        return redirect(url_for('index'))
    return render_template('form.html', item=None,
                           statuses=STATUSES, priorities=PRIORITIES)


@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
def edit(item_id):
    item = db.get_item_by_id(item_id)
    if item is None:
        abort(404)
    if request.method == 'POST':
        db.update_item(item_id, read_form())
        return redirect(url_for('index'))
    return render_template('form.html', item=item,
                           statuses=STATUSES, priorities=PRIORITIES)


@app.route('/delete/<int:item_id>', methods=['POST'])
def delete(item_id):
    if not db.delete_item(item_id):
        abort(404)
    return redirect(url_for('index'))


db.create_db_table()

if __name__ == '__main__':
    app.run(debug=True)

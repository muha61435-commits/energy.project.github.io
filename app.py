from flask import Flask, render_template_string, request

app = Flask(__name__)

html_template = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Высчитывание энергии ТЭС</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Arial; background: #f0f2f5; padding: 20px; }
        .main { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }
        .columns { display: flex; gap: 20px; }
        .col { flex: 1; background: #f8f9fa; padding: 15px; border-radius: 6px; }
        .field { margin-bottom: 10px; }
        label { display: block; font-weight: bold; margin-bottom: 5px; font-size: 14px; }
        input { width: 100%; padding: 8px; box-sizing: border-box; }
        button { width: 100%; padding: 10px; background: #007bff; color: white; border: none; cursor: pointer; font-size: 16px; }
        .box-green { background: #d4edda; padding: 12px; margin-top: 15px; border-left: 5px solid #28a745; }
        .box-orange { background: #fff3cd; padding: 12px; margin-top: 15px; border-left: 5px solid #ffc107; }
    </style>
</head>
<body>
<div class="main">
    <h2 style="text-align: center;">Проект: Высчитывание энергии ТЭС</h2>

        <div class="columns">
            <div class="col">
                <h3>Ввод выработанной энергии (кВт*ч)</h3>
                <form method="POST">
                    <div class="field">
                        <label>Энергия за утро:</label>
                        <input type="number" name="e_morning" value="{{ e_morning }}" step="any" required>
                    </div>
                    <div class="field">
                        <label>Энергия за обед:</label>
                        <input type="number" name="e_noon" value="{{ e_noon }}" step="any" required>
                    </div>
                    <div class="field">
                        <label>Энергия за вечер:</label>
                        <input type="number" name="e_evening" value="{{ e_evening }}" step="any" required>
                    </div>
                    <div class="field">
                        <label>Энергия за ночь:</label>
                        <input type="number" name="e_night" value="{{ e_night }}" step="any" required>
                    </div>
                    <div class="field">
                        <label>Потребление за сутки (кВт*ч):</label>
                        <input type="number" name="e_cons" value="{{ e_cons }}" step="any" required>
                    </div>
                    <button type="submit">Рассчитать энергию</button>
                </form>
            </div>

            <div class="col">
                {% if calc %}
                    <h3>Распределение энергии ТЭС</h3>
                    <div style="max-width: 100%; margin-bottom: 15px;">
                        <canvas id="myChart"></canvas>
                    </div>
                    
                    <div class="{% if ok %}box-green{% else %}box-orange{% endif %}">
                        <p>Выработка за сутки: <b>{{ e_day }} кВт*ч</b></p>
                        <p>Выработка за год: <b>{{ e_year }} кВт*ч</b></p>
                        <p>Потребление за год: <b>{{ e_cons_year }} кВт*ч</b></p>
                        <p>Накопленный остаток за год: <b>{{ e_balance_year }} кВт*ч</b></p>
                        <p style="font-size: 13px; margin-top: 10px;"><i>{{ msg }}</i></p>
                    </div>
                {% else %}
                    <p style="text-align: center; color: gray; padding-top: 50px;">Введите данные выработки по периодам для расчета годового баланса накопления энергии.</p>
                {% endif %}
            </div>
        </div>
</div>

{% if calc %}
<script>
    var ctx = document.getElementById('myChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Утро', 'Обед', 'Вечер', 'Ночь'],
            datasets: [{
                label: 'Выработанная энергия (кВт*ч)',
                data: [{{ e_morning }}, {{ e_noon }}, {{ e_evening }}, {{ e_night }}],
                backgroundColor: '#007bff'
            }]
        },
        options: {
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
</script>
{% endif %}

</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        e_morning = float(request.form.get('e_morning'))
        e_noon = float(request.form.get('e_noon'))
        e_evening = float(request.form.get('e_evening'))
        e_night = float(request.form.get('e_night'))
        e_cons = float(request.form.get('e_cons'))

        e_day = round(e_morning + e_noon + e_evening + e_night, 2)
        e_year = round(e_day * 365, 2)
        e_cons_year = round(e_cons * 365, 2)
        e_balance_year = round(e_year - e_cons_year, 2)

        if e_balance_year >= 0:
            ok = True
            msg = "ТЭС полностью покрывает нужды. Энергия успешно накапливается в системе."
        else:
            ok = False
            msg = "Внимание! Годовое потребление превышает выработку. Наблюдается дефицит энергии."

        return render_template_string(
            html_template, calc=True, 
            e_morning=e_morning, e_noon=e_noon, e_evening=e_evening, e_night=e_night, e_cons=e_cons,
            e_day=e_day, e_year=e_year, e_cons_year=e_cons_year, e_balance_year=e_balance_year, ok=ok, msg=msg
        )

    return render_template_string(
        html_template, calc=False, 
        e_morning=1200.0, e_noon=1500.0, e_evening=1800.0, e_night=800.0, e_cons=4000.0
    )

if __name__ == '__main__':
    app.run(debug=True, port=5001)

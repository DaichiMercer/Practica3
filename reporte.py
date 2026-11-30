from collections import defaultdict
import csv
from html import escape
import math
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parent
LANG = ["Java", "Python"]
Q = [1000, 5000, 10000, 50000, 100000, 500000, 1000000, 5000000, 10000000]
M = [16, 32, 64, 128, 256, 512]
MODOS = [(a, b) for a in ("tradicional", "strassen") for b in ("2D", "1D")]
series = defaultdict(list)
for leng in LANG:
    for rep in range(1, 4):
        with (BASE / f"{leng}_{rep}.csv").open() as f:
            filas = list(csv.DictReader(f))
        assert len(filas) == 42
        for r in filas:
            clave = (leng, r["algoritmo"], int(r["n"]), r["formato"])
            series[clave].append(r)
assert len(series) == 84 and all(len(g) == 3 for g in series.values())
assert all(len({r["resultado"] for r in g}) == 1 for g in series.values())


def medida(leng, op, n, fmt, tipo):
    datos = series[leng, op, n, fmt]
    if tipo == "ms":
        return median(int(r["ns"]) for r in datos) / 1e6
    return max(int(r["pico_bytes"]) for r in datos) / 2**20


def num(x):
    if x >= 100:
        return f"{x:,.1f}"
    if x >= 1:
        return f"{x:.2f}"
    return f"{x:.4f}"


def tabla(titulos, filas):
    head = "".join(f"<th>{s}</th>" for s in titulos)
    body = "".join("<tr>" + "".join(f"<td>{s}</td>" for s in fila) + "</tr>" for fila in filas)
    return f"<div class='scroll'><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"


def grafica(titulo, tam, grupos, tipo):
    colores = ["#006a66", "#9a426e", "#b14a0d", "#355bb1"]
    def x(n):
        return 74 + 476 * math.log(n / tam[0]) / math.log(tam[-1] / tam[0])
    valores = [medida(l, a, n, f, tipo) for l, a, f, _ in grupos for n in tam]
    if tipo == "ms":
        bajo = math.floor(math.log10(min(valores)))
        alto = math.ceil(math.log10(max(valores)))
        marcas = [10**i for i in range(bajo, alto+1)]
        def y(t):
            return 226 - 198 * (math.log10(t) - bajo) / (alto - bajo)
    else:
        paso = 5 * max(1, math.ceil(max(valores) / 25))
        alto = math.ceil(max(valores) / paso) * paso
        marcas = range(0, alto + 1, paso)
        def y(t):
            return 226 - 198 * t / alto
    partes = [f'<figure><h4>{titulo}</h4><svg role="img" viewBox="0 0 595 268"><title>{titulo}</title>']
    for v in marcas:
        partes.append(f'<path d="M74 {y(v)}H550" stroke="#d8e1df"/><text x="65" y="{y(v)+4}" text-anchor="end">{v:g}</text>')
    ticks = [10**i for i in range(3,8)] if tam == Q else tam
    for v in ticks:
        label = {1000:"1 mil",10000:"10 mil",100000:"100 mil",1000000:"1 M",10000000:"10 M"}.get(v,str(v))
        partes.append(f'<text x="{x(v)}" y="248" text-anchor="middle">{label}</text>')
    leyenda = []
    for i,(l,op,f,label) in enumerate(grupos):
        color = colores[i]
        valores = [medida(l,op,n,f,tipo) for n in tam]
        coords = " ".join(f"{x(n):.2f},{y(v):.2f}" for n,v in zip(tam,valores))
        dash = ' stroke-dasharray="6 3"' if i % 2 else ""
        partes.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.5"{dash}/>')
        for n,v in zip(tam,valores):
            partes.append(f'<circle cx="{x(n)}" cy="{y(v)}" r="3" fill="{color}"><title>{label} \u00b7 {n:,} \u00b7 {num(v)} {tipo}</title></circle>')
        leyenda.append(f'<span style="color:{color}">\u25cf {label}</span>')
    return "".join(partes) + "</svg><figcaption>" + " &nbsp; ".join(leyenda) + "</figcaption></figure>"


pagina = """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quickselect y multiplicaci\u00f3n de matrices</title><style>
*{box-sizing:border-box}body{margin:0;background:#eef2ef;color:#1c3233;font:16px/1.52 system-ui,sans-serif}
main{max-width:1180px;background:white;margin:auto;padding:clamp(18px,4vw,52px)}h1{font-size:clamp(32px,5vw,55px);line-height:1.04;max-width:940px;margin:12px 0 16px}
h2{color:#12645b;margin-top:38px;border-bottom:2px solid #89b9b0}h3{margin:24px 0 6px}h4{margin:4px 12px}
nav a{margin-right:20px;color:#12645b}p,li{max-width:92ch}figure{margin:0;border:1px solid #d9e4df;border-radius:8px;padding:8px 0;break-inside:avoid}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr));gap:10px;margin:16px 0}svg{width:100%;display:block}svg text{font:12px system-ui;fill:#375052}figcaption{text-align:center;font-size:12px}
table{width:100%;border-collapse:collapse;font:14px/1.4 system-ui;font-variant-numeric:tabular-nums}th,td{padding:6px 9px;border-bottom:1px solid #d9e3df;text-align:right}
th{background:#e7f2ec}tbody tr:nth-child(even){background:#f6f8f6}.scroll{overflow:auto}pre{padding:12px;background:#f1f5f2;overflow:auto}summary{cursor:pointer;color:#12645b;font-weight:600}
@media print{main{padding:0}body{background:white}nav{display:none}h2,h3{break-after:avoid}.scroll{overflow:visible}table{font-size:10px}}
</style><main><h1>Quickselect y multiplicaci\u00f3n de matrices</h1>
<p>Comparaci\u00f3n experimental de Java y Python \u00b7 Tiempo de ejecuci\u00f3n y memoria residente</p>
<nav><a href="#seleccion">Quickselect</a><a href="#matrices">Matrices</a><a href="#metodo">Metodolog\u00eda</a><a href="#codigo">C\u00f3digo fuente</a></nav>
<h2 id="seleccion">1. Selecci\u00f3n del elemento k</h2>
<p>Se barajaron los enteros del 1 al 10,000,000 sin repeticiones. Cada tama\u00f1o usa el prefijo de la misma permutaci\u00f3n, almacenado en 32 y en 64 bits. Como todos los tama\u00f1os son pares, se eligi\u00f3 <b>k = n/2</b>, la posici\u00f3n de la mediana inferior contando desde 1.</p>
<p>Quickselect toma el valor central del intervalo como pivote, aplica la partici\u00f3n de Hoare y conserva el lado que contiene el \u00edndice k \u2212 1. Modifica el arreglo en su lugar. Su tiempo esperado para el orden pseudoaleatorio es O(n), su peor caso es O(n\u00b2) y el espacio auxiliar de esta versi\u00f3n iterativa es O(1).</p>"""
qgrupos = [(l,"quickselect",bits,l+" "+bits+" bits") for l in LANG for bits in ("32","64")]
qfilas = []
for n in Q:
    resultado = int(series["Java","quickselect",n,"32"][0]["resultado"])
    qfilas.append([f"{n:,}",f"{n//2:,}",f"{resultado:,}"] + [num(medida(l,a,n,f,"ms")) for l,a,f,_ in qgrupos])
pagina += "<h3>Tiempo de selecci\u00f3n \u00b7 ms</h3>" + tabla(["n","k","Elemento k"]+[s[3] for s in qgrupos], qfilas)
pagina += "<h3>Consumo de memoria \u00b7 MiB</h3><p>Las dos primeras columnas num\u00e9ricas despu\u00e9s de n indican el espacio exacto del arreglo. Las cuatro restantes muestran el mayor pico residente del proceso observado en tres ejecuciones.</p>"
pagina += tabla(["n","Arreglo 32 bits","Arreglo 64 bits"]+[s[3] for s in qgrupos],
                [[f"{n:,}",f"{4*n/2**20:.4f}",f"{8*n/2**20:.4f}"]+[num(medida(l,a,n,f,"MiB")) for l,a,f,_ in qgrupos] for n in Q])
pagina += "<div class='grid'>" + grafica("Tiempo de selecci\u00f3n (ms)", Q, qgrupos, "ms") + grafica("Pico de memoria (MiB)", Q, qgrupos, "MiB") + "</div>"
pagina += """<h2 id="matrices">2. Multiplicaci\u00f3n de matrices cuadradas</h2>
<p>Cada pareja A, B contiene enteros entre \u22124 y 4 y se comparte entre todas las variantes del mismo tama\u00f1o. El m\u00e9todo tradicional acumula C[i,j] += A[i,k] \u00d7 B[k,j] en el orden i, k, j. Strassen divide cada matriz en cuatro cuadrantes, calcula siete productos recursivos y combina los resultados con sumas y restas. El costo aritm\u00e9tico pasa de O(n\u00b3) a O(n<sup>log\u20827</sup>), aproximadamente O(n<sup>2.807</sup>).</p>
<p>Se eligi\u00f3 un umbral de 32: las pruebas de 16 y 32 usan el algoritmo tradicional como caso base de Strassen. A partir de 64 se ejecutan los siete productos. Los tiempos de Strassen incluyen crear, copiar y combinar sus matrices temporales.</p>
<p><b>2D</b> almacena las filas por separado, cada una en su propio arreglo de enteros de 32 bits. <b>1D</b> guarda todas las filas consecutivas en un solo arreglo y accede al elemento (i,j) mediante i \u00d7 n + j. Una matriz de 512 \u00d7 512 ocupa exactamente 1 MiB de datos en ambos formatos, antes de contar cabeceras, referencias y memoria temporal.</p>"""
for l in LANG:
    grupos = [(l,a,f,a.capitalize()+" "+f) for a,f in MODOS]
    pagina += "<h3>"+l+"</h3>"
    for tipo, nombre in [("ms","Tiempo (ms)"),("MiB","Pico de memoria (MiB)")]:
        pagina += "<h4>"+nombre+"</h4>"+tabla(["n"]+[g[3] for g in grupos],[[str(n)]+[num(medida(l,a,n,f,tipo)) for a,f in MODOS] for n in M])
    pagina += "<div class='grid'>"+grafica(l+" \u00b7 tiempo (ms)",M,grupos,"ms")+grafica(l+" \u00b7 memoria (MiB)",M,grupos,"MiB")+"</div>"
    rapido = min(MODOS,key=lambda af:medida(l,af[0],512,af[1],"ms"))
    pagina += f"<p>A 512 \u00d7 512, la variante m\u00e1s r\u00e1pida en {l} fue <b>{rapido[0]} {rapido[1]}</b> ({num(medida(l,rapido[0],512,rapido[1],'ms'))} ms). "
    for formato in ("2D","1D"):
        t = medida(l,"tradicional",512,formato,"ms")
        s = medida(l,"strassen",512,formato,"ms")
        palabra = "menos" if s < t else "m\u00e1s"
        pagina += f"En {formato}, Strassen tard\u00f3 {abs(100*(s/t-1)):.1f}% {palabra} que el tradicional. "
    memoria_t = medida(l,"tradicional",512,rapido[1],"MiB")
    memoria_s = medida(l,"strassen",512,rapido[1],"MiB")
    pagina += f"Para el formato {rapido[1]}, el pico residente fue {num(memoria_t)} MiB con el algoritmo tradicional y {num(memoria_s)} MiB con Strassen.</p>"
pagina += """<h2 id="metodo">C\u00f3mo se midi\u00f3 y verific\u00f3</h2><ul>
<li>Entorno: Windows, AMD Ryzen 7 5700G, CPython 3.13.13 y OpenJDK Temurin 25.0.4.1 (64 bits). Tres procesos nuevos por configuraci\u00f3n, sin calentamiento previo. El resultado caracteriza una primera operaci\u00f3n, con los efectos de compilaci\u00f3n din\u00e1mica de Java. Los programas de prueba no se ejecutaron simult\u00e1neamente entre s\u00ed.</li>
<li>Tiempo: mediana de tres ejecuciones por configuraci\u00f3n con perf_counter_ns() en Python y System.nanoTime() en Java. Se excluyeron el arranque, la lectura de entradas y la verificaci\u00f3n. Los gr\u00e1ficos usan un eje de tiempo logar\u00edtmico y un eje de memoria lineal. El eje horizontal representa n en escala logar\u00edtmica.</li>
<li>Memoria: Windows GetProcessMemoryInfo, campo PeakWorkingSetSize, le\u00eddo por un proceso supervisor al finalizar el c\u00e1lculo y antes de verificar la salida. Se tom\u00f3 el m\u00e1ximo de los tres picos. Incluye el entorno de ejecuci\u00f3n, la carga de datos, temporales y p\u00e1ginas residentes. Por ello, duplicar los bytes del arreglo no necesariamente duplica la memoria total. 1 MiB = 1,048,576 bytes.</li>
<li>Datos: PCG64 de NumPy, semilla 20261126. Para cada n, un ordenamiento independiente del prefijo proporcion\u00f3 el elemento k esperado. El producto de referencia se calcul\u00f3 con NumPy en 64 bits y se compar\u00f3 por SHA-256 con todas las salidas de Java y Python, serializadas por filas como enteros little-endian de 32 bits. NumPy solo se us\u00f3 en preparaci\u00f3n y validaci\u00f3n.</li>
<li>Se completaron 84 configuraciones distintas y 252 ejecuciones verificadas. Los seis archivos CSV contienen las mediciones individuales en nanosegundos y bytes, con la salida de selecci\u00f3n o el resumen SHA-256.</li></ul>
<h2 id="codigo">C\u00f3digo y reproducci\u00f3n</h2><p>El ZIP incluye la permutaci\u00f3n de 32 bits y las parejas de matrices utilizadas. Al iniciar las pruebas, el supervisor expande la permutaci\u00f3n a un segundo archivo de 64 bits conservando todos los valores. Para regenerar desde la semilla, ejecuta <code>python preparar.py</code>. El supervisor de memoria requiere Windows. Se necesita Python con NumPy y un JDK 17 o superior.</p>
<pre>javac Algoritmos.java
python medir.py
python reporte.py</pre>
<p>Los enlaces abren los archivos originales. Tambi\u00e9n puedes desplegar el c\u00f3digo aqu\u00ed.</p>"""
for f in ["algoritmos.py","Algoritmos.java"]:
    pagina += f'<p><a href="{f}">{f}</a></p><details><summary>Ver {f}</summary><pre><code>'+escape((BASE/f).read_text("ascii"))+'</code></pre></details>'
(BASE/"Reporte.html").write_text(pagina+"</main></html>",encoding="utf-8")

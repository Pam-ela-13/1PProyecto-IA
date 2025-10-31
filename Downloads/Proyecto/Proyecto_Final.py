import FreeSimpleGUI as FlujoUsuario
import matplotlib.pyplot as GraficoRecorrido
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import random

#PRIMERO SE CALCULA EL CODIGO ASCII DE CADA TERMINO

def Calculo_Palabras_Ascii(palabra):
    total = sum(ord(c) for c in palabra)# ESTO SUMA LOS VALORES ASCII DE CADA CARACTER
    if palabra:
        total += ord(palabra[-1]) * random.uniform(1.1, 2.0) # DESPUES AGREGA UNA FRACCION DEL ULTIMO CARACTER PARA DESEMPATAR VALORES IGUALES
    return total

# CLASE PARA ALMACENAR INFORMACION DE TERMINOS SIN USAR DICCIONARIOS

class TerminoMedico:
    def __init__(self, palabra, definicion):
        self.palabra_medic = palabra
        self.definicion = definicion
        self.codigo_ascii = Calculo_Palabras_Ascii(palabra)

# DESPUES SE LEE EL ARCHIVO DE TEXTO Y SE EXTRAE LA INFORMACION

def Conseguir_Archivo_Texto(archivo):
    palabras_medic = [] # PRIMERO SE INICIALIZA UN LISTADO VACIO
    try:
        with open(archivo, 'r', encoding='utf-8') as f: # LUEGO SE ABRE EL ARCHIVO DE TEXTO EN MODO LECTURA
            for linea in f:
                linea = linea.strip() # DESPUES SE ELIMINAN ESPACIOS EN BLANCO AL INICIO Y FINAL DE CADA LINEA
                if ':' in linea:
                    palabra_medic, definicion = linea.split(':', 1) # SEGUIDO SEPARA EL TERMINO DE SU DEFINICION
                    palabras_medic.append(TerminoMedico(palabra_medic.strip(), definicion.strip()))
                    # FINALMENTE SE AGREGA EL TERMINO, DEFINICION Y CODIGO ASCII A LA LISTA
        return palabras_medic
    except:
        return []

# ORDENAMIENTO QUE SE UTILIZA ES MERGE SORT PARA GRANDES CANTIDADES DE DATOS

def merge_sort(lista):
    if len(lista) <= 1: # PRIMERO SE VERIFICA SI LA LISTA TIENE 1 O MENOS ELEMENTOS
        return lista
    medio = len(lista) // 2
    izquierda = merge_sort(lista[:medio])
    derecha = merge_sort(lista[medio:])
    return Combinar_Listas(izquierda, derecha) # FINALMENTE SE MEZCLAN LAS DOS MITADES ORDENADAS

def Combinar_Listas(izquierda, derecha):
    resultado = [] # PRIMERO SE INICIALIZA UNA LISTA VACIA
    i = j = 0
    while i < len(izquierda) and j < len(derecha): # DESPUES SE COMPARAN LOS ELEMENTOS DE AMBAS LISTAS
        if izquierda[i][0] <= derecha[j][0]: # AQUI SE VERIFICA CUAL ES MENOR
            resultado.append(izquierda[i]) # SEGUIDO SE AGREGA EL ELEMENTO MENOR A LA LISTA RESULTADO
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado

# FUNCION QUE SE ENCARGA DE DAR EL ORDEN FINAL SEGUN EL TIPO SELECCIONADO

def Tipo_Orden(palabras_medic, tipo='ascendente'):
    if tipo == 'ascii':
        lista_para_ordenar = [(t.codigo_ascii, t) for t in palabras_medic] # SE ORDENA POR CODIGO ASCII
    else:
        lista_para_ordenar = [(t.palabra_medic.lower(), t) for t in palabras_medic] # SE ORDENA POR TERMINO ALFABETICAMENTE
    
    lista_ordenada = merge_sort(lista_para_ordenar)
    resultado = [item[1] for item in lista_ordenada]
    
    if tipo == 'descendente':
        resultado.reverse()
    
    return resultado

# PASO IMPORTANTE SE CONSTRUYE EL GRAFO DIRECTAMENTE DESDE LA LISTA DE TERMINOS

def Made_Grafo(palabras_medic):
    grafo = {} # PRIMERO SE INICIALIZA
    c = len(palabras_medic)
    
    for i, elem in enumerate(palabras_medic): # AQUI SE RECORRE CADA TERMINO
        vecinos = []
        for organiza in range(-3, 4): # AQUI SE HACE LA ESTRUCTURA DE LOS VECINOS CON UN RANGO DE 3 ANTES Y 3 DESPUES
            if organiza == 0:
                continue
            nivel = i + organiza
            if 0 <= nivel < c:
                vecinos.append(palabras_medic[nivel].palabra_medic) # SE AGREGA EL VECINO SI ESTA DENTRO DEL RANGO VALIDO
        grafo[elem.palabra_medic] = vecinos
    
    return grafo

# SE UTILIZA UNA CLASE PARA CONSTRUIR EL ARBOL BINARIO DE BUSQUEDA

class NodoArbol:
    def __init__(self, termino_obj): # CONSTRUCTOR DE LA CLASE NODO ARBOL
        self.termino = termino_obj
        self.palabra_medic = termino_obj.palabra_medic
        self.definicion = termino_obj.definicion
        self.codigo_ascii = termino_obj.codigo_ascii
        self.izq = None
        self.der = None

# FUNCION PARA CONSTRUIR EL ARBOL BINARIO DE BUSQUEDA DIRECTAMENTE

def Made_Arbol(palabras_medic):
    def Insertar_Nuevo(raiz, elemento):
        if not raiz:
            return NodoArbol(elemento) # SE INICIALIZA UN NUEVO NODO SI LA RAIZ ES NULA

        if elemento.codigo_ascii < raiz.codigo_ascii: # AQUI SE COMPARA EL CODIGO ASCII PARA UBICAR EL LUGAR CORRECTO
            raiz.izq = Insertar_Nuevo(raiz.izq, elemento)
        elif elemento.codigo_ascii > raiz.codigo_ascii: # SI ES MAYOR SE VA A LA DERECHA
            raiz.der = Insertar_Nuevo(raiz.der, elemento)
        else:
            if elemento.palabra_medic.lower() < raiz.palabra_medic.lower(): # EN CASO DE EMPATE SE USA EL ORDEN ALFABETICO
                raiz.izq = Insertar_Nuevo(raiz.izq, elemento)
            else:
                raiz.der = Insertar_Nuevo(raiz.der, elemento)
        return raiz
    
    raiz = None # SE INICIALIZA LA RAIZ DEL ARBOL COMO NULA
    for elemento in palabras_medic: # PARA CADA TERMINO SE INSERTA EN EL ARBOL
        raiz = Insertar_Nuevo(raiz, elemento)
    return raiz

# FUNCION PARA CONVERTIR EL ARBOL EN GRAFO PARA LA BUSQUEDA

def Convert_Arbol_Grafo(raiz):
    grafo = {} # SE INICIALIZA EL GRAFO
    data_nodos = {}

    def recorrer(nodo, padre=None): # ESTA ES LA FUNCION RECURSIVA PARA RECORRER EL ARBOL
        if not nodo:
            return # SI EL NODO ES NULO SE RETORNA

        vecinos = []
        data_nodos[nodo.palabra_medic] = { # AQUI SE ALMACENA LA INFORMACION DEL NODO
            'izq': nodo.izq.palabra_medic if nodo.izq else None,
            'der': nodo.der.palabra_medic if nodo.der else None,
            'padre': padre.palabra_medic if padre else None,
            'definicion': nodo.definicion,
            'ascii': nodo.codigo_ascii
        }
        
        if padre:
            vecinos.append(padre.palabra_medic) # SE AGREGA EL PADRE COMO VECINO
        if nodo.izq:
            vecinos.append(nodo.izq.palabra_medic) # SE AGREGA EL HIJO IZQUIERDO COMO VECINO
            recorrer(nodo.izq, nodo)
        if nodo.der:
            vecinos.append(nodo.der.palabra_medic) # SE AGREGA EL HIJO DERECHO COMO VECINO
            recorrer(nodo.der, nodo)
        
        grafo[nodo.palabra_medic] = vecinos # DESPUES SE LE ASIGNA LA LISTA DE VECINOS AL NODO ACTUAL
    
    recorrer(raiz)
    return grafo, data_nodos

# FUNCION DE BUSQUEDA BIDIRECCIONAL

def Search_Bidireccional(grafo, inicio, objetivo):
    if inicio == objetivo:
        return {
            'camino': [inicio],
            'ida': [inicio],
            'vuelta': [],
            'encuentro': inicio,
            'arbol_ida': {inicio: None},
            'arbol_vuelta': {}
        }
    
    if inicio not in grafo or objetivo not in grafo: # SI ALGUNO DE LOS NODOS NO ESTA EN EL GRAFO SE RETORNA NULO
        return None
    
    # AQUI SE INICIALIZAN LOS ARBOLES Y COLAS DE BUSQUEDA
    arbol_ida = {inicio: None}
    arbol_vuelta = {objetivo: None}
    
    cola_ida = [inicio]
    cola_vuelta = [objetivo]
    
    while cola_ida and cola_vuelta: # MIENTRAS HAYA NODOS EN AMBAS COLAS SE CONTINUA LA BUSQUEDA
        nodo = cola_ida.pop(0)
        for vecino in grafo.get(nodo, []):
            if vecino not in arbol_ida: # SI EL VECINO NO HA SIDO EXPLORADO SE AGREGA AL ARBOL Y COLA
                arbol_ida[vecino] = nodo
                cola_ida.append(vecino)
                if vecino in arbol_vuelta:
                    return made_way(vecino, arbol_ida, arbol_vuelta)
        
        # LO MISMO PARA LA BUSQUEDA DESDE EL OBJETIVO
        nodo = cola_vuelta.pop(0)
        for vecino in grafo.get(nodo, []):
            if vecino not in arbol_vuelta:
                arbol_vuelta[vecino] = nodo
                cola_vuelta.append(vecino)
                if vecino in arbol_ida:
                    return made_way(vecino, arbol_ida, arbol_vuelta)
    
    return None

# FUNCION PARA RECONSTRUIR EL CAMINO ENCONTRADO

def made_way(encuentro, arbol_ini, come_arbol):
    camino_ida = []
    w = encuentro
    while w is not None: # SE HACE EL CAMINO DE IDA DESDE EL ENCUENTRO HASTA EL INICIO
        camino_ida.append(w)
        w = arbol_ini[w]
    camino_ida.reverse()
    
    camino_vuelta = [] # LO MISMO PARA EL CAMINO DE VUELTA
    w = come_arbol[encuentro]
    while w is not None:
        camino_vuelta.append(w)
        w = come_arbol[w]

    return { # FINALMENTE SE RETORNA EL CAMINO COMPLETO Y LOS ARBOLES
        'camino': camino_ida + camino_vuelta,
        'ida': camino_ida,
        'vuelta': camino_vuelta,
        'encuentro': encuentro,
        'arbol_ida': arbol_ini,
        'arbol_vuelta': come_arbol
    }

# FUNCION PARA OBTENER EL CODIGO ASCII DE UN TERMINO

def obtener_codigo_ascii(palabra_medic, terminos_ord):
    for t in terminos_ord: # PRIMERO SE BUSCA EN LA LISTA ORDENADA
        if t.palabra_medic == palabra_medic: # SI SE ENCUENTRA SE RETORNA EL CODIGO ASCII
            return int(t.codigo_ascii)
    return int(Calculo_Palabras_Ascii(palabra_medic)) # SI NO SE ENCUENTRA SE CALCULA Y RETORNA

# FUNCION PARA VISUALIZAR EL ARBOL GENERADOR CON MATPLOTLIB

def See_Arbol_Generador(resultado, tipo_estructura, data_nodos, terminos_ord):
    arbol_ini = resultado['arbol_ida']
    come_arbol = resultado['arbol_vuelta']
    encuentro = resultado['encuentro']
    
    # BUSCAR EL OBJETIVO DE FORMA SEGURA
    objetivo_lista = [n for n in come_arbol.keys() if come_arbol[n] is None]
    if not objetivo_lista:
        # SI NO HAY ARBOL DE VUELTA, EL OBJETIVO ES EL ENCUENTRO
        objetivo = encuentro
    else:
        objetivo = objetivo_lista[0]
    
    Full_Nodos = len(arbol_ini) + len(come_arbol) - 1 if come_arbol else len(arbol_ini)
    
    # OBTENER LA DEFINICION DEL TERMINO DE ENCUENTRO
    definicion_encuentro = ''
    definicion_objetivo = ''
    if data_nodos and encuentro in data_nodos:
        definicion_encuentro = data_nodos[encuentro].get('definicion', 'Sin definición')
    else:
        # BUSCAR EN LA LISTA ORDENADA SI NO ESTA EN data_nodos
        for t in terminos_ord:
            if t.palabra_medic == encuentro:
                definicion_encuentro = t.definicion
                break

    if data_nodos and objetivo in data_nodos:
        definicion_objetivo = data_nodos[objetivo].get('definicion', 'Sin definición')
    else:
        # BUSCAR EN LA LISTA ORDENADA SI NO ESTA EN data_nodos
        for t in terminos_ord:
            if t.palabra_medic == objetivo:
                definicion_objetivo = t.definicion
                break

    
    layout = [
        [FlujoUsuario.Text('ARBOL GENERADOR', font=('Arial', 12, 'bold'))],
        [FlujoUsuario.Text(f'Total Nodos: {Full_Nodos} | Recorrido de ida: {len(arbol_ini)} | Recorrido de vuelta: {len(come_arbol)}')],
        [FlujoUsuario.Text(f'Palabra del objetivo: {objetivo}', font=('Arial', 10, 'bold'), text_color='orange')],
        [FlujoUsuario.Text(f'Definición: {definicion_objetivo}', font=('Arial', 9), size=(120, 2))],
        [FlujoUsuario.Text(f'Palabra de encuentro: {encuentro}', font=('Arial', 10, 'bold'), text_color='orange')],
        [FlujoUsuario.Text(f'Definición: {definicion_encuentro}', font=('Arial', 9), size=(120, 2))],
        [FlujoUsuario.HorizontalSeparator()],
        [FlujoUsuario.Canvas(key='canvas', size=(1400, 750))], # SE CREA EL CANVAS PARA EL GRAFICO DEL ARBOL GENERADOR
    ]
    
    window = FlujoUsuario.Window('Arbol Generador', layout, finalize=True, modal=True, resizable=True) # SE ABRE LA VENTANA DEL ARBOL GENERADOR
    
    def draw_grafico():
        variable_canvas = window['canvas']
        canvas = variable_canvas.TKCanvas # AQUI SE UTILIZA TKINTER PARA EL CANVAS
        
        for widget in canvas.winfo_children(): # PARA CADA WIDGET DENTRO DEL CANVAS SE DESTRUYE EL ANTERIOR
            widget.destroy()
        
        figurita = Figure(figsize=(16, 9), dpi=100)
        crear_figura = figurita.add_subplot(111)

        draw_arbol_jerar(crear_figura, arbol_ini, come_arbol, encuentro, terminos_ord)

        figure_canvas = FigureCanvasTkAgg(figurita, canvas) # SE AÑADE EL GRAFICO AL CANVAS
        figure_canvas.draw()
        figure_canvas.get_tk_widget().pack(side='top', fill='both', expand=1) # SE PREPARA PARA MOSTRARSE EN LA VENTANA
    
    draw_grafico()
    
    while True:
        evento, valores = window.read() # SE MANTIENE LA VENTANA ABIERTA HASTA QUE SE CIERRE
        if evento in (FlujoUsuario.WIN_CLOSED, 'Cerrar'):
            break
    
    window.close()

def draw_arbol_jerar(crear_figura, arbol_ini, come_arbol, encuentro, terminos_ord):

    crear_figura.clear()
    crear_figura.set_title('Arbol Generador', 
                 fontsize=14, fontweight='bold', pad=15)
    crear_figura.axis('off')
    
    raiz_ini = [n for n in arbol_ini.keys() if arbol_ini[n] is None][0]
    
    # BUSCAR RAIZ DE VUELTA DE FORMA SEGURA
    come_raiz_lista = [n for n in come_arbol.keys() if come_arbol[n] is None]
    come_raiz = come_raiz_lista[0] if come_raiz_lista else encuentro
    
    niveles_ini = niveles_organiza(arbol_ini, raiz_ini, invertir=False) # AQUI SE ORGANIZAN LOS NIVELES DEL ARBOL IDA
    
    # ORGANIZAR NIVELES DE VUELTA SOLO SI EXISTE ARBOL DE VUELTA
    if come_arbol:
        come_niveles = niveles_organiza(come_arbol, come_raiz, invertir=False) # AQUI SE ORGANIZAN LOS NIVELES DEL ARBOL DE VUELTA
    else:
        come_niveles = []
    
    posiciones = {}
    nivel_height = 1.8
    espaciado_horizontal = 1.5
    
    # ESTO POCISIONA EL ARBOL IDA IZQ
    x_inicio_ini = -10
    y_inicio = 12
    
    for indice_nivel, nodos in enumerate(niveles_ini): # PARA CADA NIVEL SE OBTIENEN LAS POSICIONES
        y = y_inicio - (indice_nivel * nivel_height)
        ancho_nivel = len(nodos) * espaciado_horizontal
        
        for i, nodo in enumerate(nodos): # AQUI SE CALCULAN LAS POSICIONES X Y
            x = x_inicio_ini - (ancho_nivel / 2) + (i * espaciado_horizontal) + espaciado_horizontal / 2
            posiciones[nodo] = (x, y)
    
    # ESTO POCISIONA EL ARBOL VUELTA DER
    x_inicio_vuelta = 10
    
    if come_niveles:  # SOLO SI HAY NIVELES DE VUELTA
        for indice_nivel, nodos in enumerate(come_niveles): # PARA CADA NIVEL SE OBTIENEN LAS POSICIONES
            y = y_inicio - (indice_nivel * nivel_height)
            ancho_nivel = len(nodos) * espaciado_horizontal

            for i, nodo in enumerate(nodos): # AQUI SE CALCULAN LAS POSICIONES X Y
                x = x_inicio_vuelta - (ancho_nivel / 2) + (i * espaciado_horizontal) + espaciado_horizontal / 2
                posiciones[nodo + '_vuelta'] = (x, y)
    
    # DIBUJAR LAS ARISTAS PARA LA IDA
    for nodo, padre in arbol_ini.items(): # PARA CADA NODO Y SU PADRE SE DIBUJAN LAS ARISTAS
        if padre and nodo in posiciones and padre in posiciones: # AQUI SE VERIFICA QUE AMBOS ESTEN EN POSICIONES
            x1, y1 = posiciones[padre]
            x2, y2 = posiciones[nodo]
            color = '#F75104' if nodo == encuentro else "#00FF4C"
            width = 3 if nodo == encuentro else 2 # SE AGREGA UNA DISTINCION DE COLOR Y ANCHO SI ES EL NODO DE ENCUENTRO
            crear_figura.plot([x1, x2], [y1, y2], color=color, linewidth=width, zorder=1, alpha=0.7)
            crear_figura.annotate('', xy=(x2, y2), xytext=(x1, y1),
                       arrowprops=dict(arrowstyle='->', color=color, lw=width, alpha=0.7))
    
    # LO MISMO PARA LA VUELTA
    if come_arbol:  # SOLO SI EXISTE ARBOL DE VUELTA
        for nodo, padre in come_arbol.items():
            nodo_key = nodo + '_vuelta'
            padre_key = padre + '_vuelta' if padre else None
            
            if padre and nodo_key in posiciones and padre_key in posiciones:
                x1, y1 = posiciones[padre_key]
                x2, y2 = posiciones[nodo_key]
                color = '#0000AA' if nodo == encuentro else '#4169E1'
                width = 3 if nodo == encuentro else 2
                crear_figura.plot([x1, x2], [y1, y2], color=color, linewidth=width, zorder=1, alpha=0.7)
                crear_figura.annotate('', xy=(x2, y2), xytext=(x1, y1),
                           arrowprops=dict(arrowstyle='->', color=color, lw=width, alpha=0.7))
    
    # SE DIBUJA LA LINEA QUE UNE AMBOS ARBOLES EN EL PUNTO DE ENCUENTRO
    if come_arbol and encuentro in arbol_ini and encuentro in come_arbol:
        encuentro_key_vuelta = encuentro + '_vuelta'
        if encuentro in posiciones and encuentro_key_vuelta in posiciones: # SI AMBOS NODOS ESTAN EN POSICIONES
            x1, y1 = posiciones[encuentro]
            x2, y2 = posiciones[encuentro_key_vuelta]
            crear_figura.plot([x1, x2], [y1, y2], color='gold', linewidth=5, 
                   linestyle='--', zorder=5, alpha=0.95)
    
    # SE DIBUJAN LOS NODOS INI
    for nodo in arbol_ini.keys(): # PARA CADA NODO SE DIBUJAN LOS CIRCULOS
        if nodo in posiciones:
            x, y = posiciones[nodo]
            
            if nodo == raiz_ini: # SE ASIGNA COLOR SEGUN EL TIPO DE NODO
                color = "#23CA98"
                edge_color = 'darkgreen'
                edge_width = 3
            elif nodo == encuentro:
                color = '#FFD700'
                edge_color = 'orange'
                edge_width = 4
            else:
                color = "#295E29"
                edge_color = 'black'
                edge_width = 2
            
            nodo_circulo = GraficoRecorrido.Circle((x, y), 0.4, color=color, ec=edge_color, 
                              linewidth=edge_width, zorder=3) # SE CREA EL CIRCULO DEL NODO
            crear_figura.add_patch(nodo_circulo) # SE AGREGA EL CIRCULO AL GRAFICO
            
            codigo_ascii = obtener_codigo_ascii(nodo, terminos_ord) # ESTO OBTIENE EL CODIGO ASCII PARA MOSTRAR
            crear_figura.text(x, y, str(codigo_ascii), ha='center', va='center', 
                   fontsize=8, fontweight='bold', zorder=4, color='black')

    # SE DIBUJAN LOS NODOS COMEBACK
    if come_arbol:  # SOLO SI EXISTE ARBOL DE VUELTA
        for nodo in come_arbol.keys():
            nodo_key = nodo + '_vuelta'
            if nodo_key in posiciones:
                x, y = posiciones[nodo_key]
                
                if nodo == come_raiz:
                    color = '#FF0000'
                    edge_color = 'darkred'
                    edge_width = 3
                elif nodo == encuentro:
                    color = '#FFD700'
                    edge_color = 'orange'
                    edge_width = 4
                else:
                    color = '#87CEEB'
                    edge_color = 'black'
                    edge_width = 2
                
                nodo_circulo = GraficoRecorrido.Circle((x, y), 0.4, color=color, ec=edge_color, 
                                  linewidth=edge_width, zorder=3)
                crear_figura.add_patch(nodo_circulo)
                
                codigo_ascii = obtener_codigo_ascii(nodo, terminos_ord)
                crear_figura.text(x, y, str(codigo_ascii), ha='center', va='center', 
                       fontsize=8, fontweight='bold', zorder=4, color='black')
    
    # AÑADE ETIQUETAS PARA LOS ARBOLES
    crear_figura.text(x_inicio_ini, y_inicio + 2, 'IDA =====>', 
           fontsize=13, fontweight='bold', color='white', ha='center',
           bbox=dict(boxstyle='round,pad=0.6', facecolor='green', alpha=0.8))
    
    if come_arbol:  # SOLO SI EXISTE ARBOL DE VUELTA
        crear_figura.text(x_inicio_vuelta, y_inicio + 2, '<===== VUELTA', 
               fontsize=13, fontweight='bold', color='white', ha='center',
               bbox=dict(boxstyle='round,pad=0.6', facecolor='blue', alpha=0.8))
    
    crear_figura.set_xlim(-18, 18)
    crear_figura.set_ylim(-3, 16)
    crear_figura.set_aspect('equal')

def niveles_organiza(arbol, raiz, invertir=False):
    niveles = [[raiz]]
    nodos_explorados = {raiz}
    
    while True: # MIENTRAS HAYA NODOS PARA EXPLORAR SE CONTINUA LA BUSQUEDA
        ultimo_nivel = niveles[-1]
        nuevo_nivel = []
        for nodo in ultimo_nivel: # PARA CADA NODO SE BUSCAN SUS HIJOS
            hijos = [n for n, p in arbol.items() if p == nodo and n not in nodos_explorados] # SE OBTIENEN LOS HIJOS NO EXPLORADOS
            nuevo_nivel.extend(hijos)
            nodos_explorados.update(hijos)
        
        if not nuevo_nivel: # SI NO HAY NUEVOS NODOS AQUI SE DETIENE
            break
        niveles.append(nuevo_nivel)
    
    return niveles if not invertir else list(reversed(niveles)) # FINALMENTE SE RETORNA LA LISTA DE NIVELES

# FUNCION PARA MOSTRAR LA EXPLICACION TEXTUAL DEL CAMINO ENCONTRADO

def see_textual_way(resultado):
    camino = resultado['camino']
    ida = resultado['ida']
    encuentro = resultado['encuentro']
    arbol_ini = resultado['arbol_ida']
    come_arbol = resultado['arbol_vuelta']
    
    inicio = [n for n in arbol_ini.keys() if arbol_ini[n] is None][0]
    
    # BUSCAR OBJETIVO DE FORMA SEGURA
    objetivo_lista = [n for n in come_arbol.keys() if come_arbol[n] is None]
    objetivo = objetivo_lista[0] if objetivo_lista else encuentro
    
    camino_vuelta_real = []
    nodo_actual = encuentro
    while nodo_actual is not None: # MIENTRAS HAYA NODOS SE CONSTRUYE EL CAMINO DE VUELTA
        camino_vuelta_real.append(nodo_actual)
        nodo_actual = come_arbol.get(nodo_actual)
    camino_vuelta_real.reverse()
    
    contenido = []
    contenido.append('╔' + '═'*78 + '╗')
    contenido.append('║' + ' '*15 + 'RECORRIDO COMPLETO' + ' '*45 + '║')
    contenido.append('╚' + '═'*78 + '╝')
    contenido.append('')
    contenido.append(f'Nodo inicial:    {inicio}')
    contenido.append(f'Nodo Objetivo:  {objetivo}')
    contenido.append(f'Punto de choque: {encuentro}')
    contenido.append(f'Tamaño del camino: {len(camino)} nodos')
    contenido.append('')
    
    contenido.append('┌' + '─'*78 + '┐')
    contenido.append('│  RECORRIDO DE IDA - CHOQUE' + ' '*51 + '│')
    contenido.append('└' + '─'*78 + '┘')
    contenido.append(f'Total de los nodos explorados: {len(arbol_ini)}')
    contenido.append('')
    for i, nodo in enumerate(ida, 1):
        if i == 1:
            marca = ' <===== INICIO'
        elif nodo == encuentro:
            marca = ' <===== ENCUENTRO'
        else:
            marca = ''
        contenido.append(f'  {i:3d}. {nodo}{marca}')
    
    contenido.append('')
    contenido.append('┌' + '─'*78 + '┐')
    contenido.append('│  RECORRIDO VUELTA - CHOQUE' + ' '*51 + '│')
    contenido.append('└' + '─'*78 + '┘')
    contenido.append(f'Total de los nodos explorados: {len(come_arbol)}')
    contenido.append('')
    for i, nodo in enumerate(camino_vuelta_real, 1):
        if i == 1:
            marca = ' <===== OBJETIVO'
        elif nodo == encuentro:
            marca = ' <===== ENCUENTRO'
        else:
            marca = ''
        contenido.append(f'  {i:3d}. {nodo}{marca}')

    contenido.append('')
    contenido.append('╔' + '═'*78 + '╗')
    contenido.append('║  RECORRIDO COMPLETO' + ' '*58 + '║')
    contenido.append('╚' + '═'*78 + '╝')
    contenido.append('')
    
    lineas_camino = []
    linea_actual = ''
    for parte in camino: # AQUI SE SEPARA EL CAMINO EN LINEAS DE 75 CARACTERES MAXIMO
        if len(linea_actual) + len(parte) + 4 < 75:
            if linea_actual:
                linea_actual += ' ===> ' + parte
            else:
                linea_actual = parte
        else:
            lineas_camino.append(linea_actual)
            linea_actual = '     ===> ' + parte
    if linea_actual:
        lineas_camino.append(linea_actual)
    
    for linea in lineas_camino:
        contenido.append(linea)
    
    contenido.append('')
    contenido.append('═'*80)
    contenido.append(f'TOTAL DE NODOS EXPLORADOS: {len(arbol_ini) + len(come_arbol) - 1}')
    contenido.append('═'*80)
    
    layout = [
        [FlujoUsuario.Text('Detalle del Recorrido', font=('Arial', 14, 'bold'), justification='center', expand_x=True)],
        [FlujoUsuario.HorizontalSeparator()],
        [FlujoUsuario.Multiline('\n'.join(contenido), size=(90, 40), font=('Courier', 9), 
                     disabled=True, background_color='white', text_color='black')],
        [FlujoUsuario.Button('Cerrar', size=(15, 1))]
    ]
    
    window = FlujoUsuario.Window('Detalle del Recorrido', layout, modal=True, finalize=True)
    
    while True:
        event, values = window.read()
        if event in (FlujoUsuario.WIN_CLOSED, 'Cerrar'):
            break
    
    window.close()

# FLUJO PRINCIPAL DEL PROGRAMA

def main():
    # CARGAR PALABRAS MEDICAS
    palabras_medic = Conseguir_Archivo_Texto('palabras.txt')
    if not palabras_medic:
        FlujoUsuario.popup_error('Fallo al cargar el archivo')
        return
    
    # BANDERAS PARA EL FLUJO
    terminos_ord = None
    grafo = None
    data_nodos = None
    tipo_estructura = None
    lista_terminos = []
    ultimo_resultado = None
    
    # INTERFACE PRINCIPAL USUARIO
    col_paso1 = [
        [FlujoUsuario.Text('PASO 1: ORDENAMIENTO', font=('Arial', 12, 'bold'), text_color='blue')],
        [FlujoUsuario.HorizontalSeparator()],
        [FlujoUsuario.Radio('Ascendente (A-Z)', 'orden', True, key='asc', enable_events=True)],
        [FlujoUsuario.Radio('Descendente (Z-A)', 'orden', key='desc', enable_events=True)],
        [FlujoUsuario.Radio('Por Código ASCII', 'orden', key='ascii', enable_events=True)],
        [FlujoUsuario.Text('')],
        [FlujoUsuario.Button('Aplicar Ordenamiento', size=(20, 1), key='btn_ordenar')],
        [FlujoUsuario.Text('', key='msg_paso1', size=(25, 2), text_color='green')]
    ]
    
    col_paso2 = [
        [FlujoUsuario.Text('PASO 2: ESTRUCTURA', font=('Arial', 12, 'bold'), text_color='blue')],
        [FlujoUsuario.HorizontalSeparator()],
        [FlujoUsuario.Radio('Grafo', 'estr', True, key='grafo', enable_events=True, disabled=True)],
        [FlujoUsuario.Radio('Arbol', 'estr', key='arbol', enable_events=True, disabled=True)],
        [FlujoUsuario.Text('')],
        [FlujoUsuario.Button('Designar estructura', size=(20, 1), key='btn_estructura', disabled=True)],
        [FlujoUsuario.Text('', key='msg_paso2', size=(25, 2), text_color='green')]
    ]
    
    col_paso3 = [
        [FlujoUsuario.Text('PASO 3: BUSQUEDA', font=('Arial', 12, 'bold'), text_color='blue')],
        [FlujoUsuario.HorizontalSeparator()],
        [FlujoUsuario.Text('Palabra inicial:')],
        [FlujoUsuario.Combo([], key='inicio', size=(30, 1), disabled=True)],
        [FlujoUsuario.Text('Palabra final:')],
        [FlujoUsuario.Combo([], key='objetivo', size=(30, 1), disabled=True)],
        [FlujoUsuario.Text('')],
        [FlujoUsuario.Button('Buscar Camino', size=(20, 1), key='btn_buscar', disabled=True)],
        [FlujoUsuario.Button('Ver Explicación Textual', size=(20, 1), key='btn_explicacion', disabled=True)],
        [FlujoUsuario.Text('', key='msg_paso3', size=(25, 3), text_color='green')]
    ]
    
    layout = [
        [FlujoUsuario.Text('PROYECTO FINAL UNIDAD 1 IA', font=('Arial', 16, 'bold'), justification='center', expand_x=True)],
        [FlujoUsuario.Text(f'Palabras cargadas: {len(palabras_medic)}', font=('Arial', 10), justification='center', expand_x=True)],
        [FlujoUsuario.HorizontalSeparator()],
        [FlujoUsuario.Column(col_paso1, vertical_alignment='top'), 
         FlujoUsuario.VerticalSeparator(),
         FlujoUsuario.Column(col_paso2, vertical_alignment='top'),
         FlujoUsuario.VerticalSeparator(),
         FlujoUsuario.Column(col_paso3, vertical_alignment='top')],
        [FlujoUsuario.HorizontalSeparator()],
        [FlujoUsuario.Button('Salir', size=(15, 1))]
    ]
    
    window = FlujoUsuario.Window('PROYECTO FINAL UNIDAD 1 IA', layout, finalize=True, size=(1000, 450))
    
    while True:
        event, values = window.read()
        
        if event in (FlujoUsuario.WIN_CLOSED, 'Salir'):
            break
        
        # AQUI SE REPRESENTA EL FLUJO PASO 1: Ordenar términos
        if event == 'btn_ordenar':
            window['msg_paso1'].update('Ordenando...')
            window.refresh()
            
            tipo = 'ascii' if values['ascii'] else 'descendente' if values['desc'] else 'ascendente'
            terminos_ord = Tipo_Orden(palabras_medic, tipo)
            
            window['msg_paso1'].update(f'✓ Ordenado: {tipo}\n{len(terminos_ord)} términos')
            
            # DESHABILITAR PASOS SIGUIENTES
            window['grafo'].update(disabled=False)
            window['arbol'].update(disabled=False)
            window['btn_estructura'].update(disabled=False)
            
            # AQUI SE REINICIAN VARIABLES DE PASOS SIGUIENTES
            grafo = None
            tipo_estructura = None
            window['msg_paso2'].update('')
            window['msg_paso3'].update('')
            window['btn_buscar'].update(disabled=True)
            window['btn_explicacion'].update(disabled=True)
            window['inicio'].update(values=[], disabled=True)
            window['objetivo'].update(values=[], disabled=True)
        
        # AQUI SE REPRESENTA EL FLUJO PASO 2: Construir estructura
        elif event == 'btn_estructura':
            if terminos_ord is None:
                FlujoUsuario.popup_error('Primero debes ordenar los términos')
                continue
            
            window['msg_paso2'].update('Construyendo...')
            window.refresh()
            
            if values['arbol']:
                arbol = Made_Arbol(terminos_ord)
                grafo, data_nodos = Convert_Arbol_Grafo(arbol)
                tipo_estructura = 'arbol'
                window['msg_paso2'].update(f'Arbol construido')
            else:
                grafo = Made_Grafo(terminos_ord)
                data_nodos = {}
                tipo_estructura = 'grafo'
                window['msg_paso2'].update(f'Grafo construido')
            
            # SE PREPARA LA LISTA DE TERMINOS PARA EL PASO 3
            lista_terminos = sorted([n for n in grafo.keys() if grafo.get(n, [])])
            
            # SE PUEDE REALIZAR LA BUSQUEDA AHORA OSEA PASO 3
            window['inicio'].update(values=lista_terminos, disabled=False)
            window['objetivo'].update(values=lista_terminos, disabled=False)
            window['btn_buscar'].update(disabled=False)
            window['msg_paso3'].update('')
            window['btn_explicacion'].update(disabled=True)
            ultimo_resultado = None
        
        # AQUI SE REPRESENTA EL FLUJO PASO 3: Realizar busqueda
        elif event == 'btn_buscar':
            if grafo is None:
                FlujoUsuario.popup_error('Primero debes construir la estructura')
                continue
            
            ini = values['inicio']
            obj = values['objetivo']
            
            if not ini or not obj:
                FlujoUsuario.popup_error('Selecciona ambas palabras para la búsqueda')
                continue
            if ini == obj:
                FlujoUsuario.popup_error("Las palabras seleccionadas no pueden ser iguales.")
                continue

            window['msg_paso3'].update('Buscando...')
            window.refresh()
            
            try:
                resultado = Search_Bidireccional(grafo, ini, obj)
                
                if resultado:
                    ultimo_resultado = resultado
                    window['msg_paso3'].update(f'Se encontro un camino\n{len(resultado["camino"])} nodos en el camino\nTotal explorados: {len(resultado["arbol_ida"]) + len(resultado["arbol_vuelta"]) - 1}')
                    window['btn_explicacion'].update(disabled=False)
                    See_Arbol_Generador(resultado, tipo_estructura, data_nodos, terminos_ord)
                else:
                    window['msg_paso3'].update('No hay un camino entre\nlas palabras seleccionadas')
                    window['btn_explicacion'].update(disabled=True)
                    FlujoUsuario.popup_error('No se encontró un camino entre las palabras seleccionadas.\nVerifica tu selección')
                    
            except Exception as e:
                window['msg_paso3'].update('Error en la búsqueda')
                window['btn_explicacion'].update(disabled=True)
                FlujoUsuario.popup_error(f"Ocurrió un error durante la búsqueda:\n{str(e)}")

        # AQUI SE ACTIVA LA EXPLICACION TEXTUAL DEL CAMINO ENCONTRADO
        elif event == 'btn_explicacion':
            if ultimo_resultado:
                see_textual_way(ultimo_resultado)
            else:
                FlujoUsuario.popup_error('Primero debes realizar una búsqueda')
    
    window.close()

if __name__ == "__main__":
    main()
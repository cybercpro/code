# conocimiento/base_conocimiento.py
# Base de conocimiento del bot, codificada a partir de los manuales:
#  - "18 Patrones de velas que debes conocer" (Trading FX, 2020)
#  - "Manual de Velas Japonesas" (Ustinpowuer, Invertía)
#  - "Manual Avanzado de Trading" (Juan Enrique Cadiñanos, Admiral Markets)
#  - Tesis UNICEN: "Sistema de análisis de estratégias para trading de opciones binarias" (Píngaro, 2015)
#
# Este módulo no es entrenable. Contiene texto estructurado que el bot puede
# referenciar para mostrar al usuario y como base teórica en su código.


class BaseConocimiento:
    """
    Acceso al conocimiento teórico integrado en el bot.
    """

    # ================================================================
    # 1. INTRODUCCIÓN A LAS VELAS JAPONESAS
    # ================================================================
    INTRO_VELAS = """
    VELAS JAPONESAS - INTRODUCCIÓN
    =================================================================
    Las velas japonesas fueron creadas en el siglo XVIII en Japón, dentro del
    primer mercado de futuros del mundo, el Dojima Rice, con el objetivo de
    anticiparse al precio del arroz y establecer contratos de futuros rentables.

    Son la representación visual del movimiento en el precio de un activo
    mediante el uso de distintas temporalidades (30 segundos, 5 minutos, un día,
    semanas, meses). En su conjunto forman el gráfico de velas.

    PARTES DE UNA VELA:
      * Cuerpo: muestra el intervalo entre apertura y cierre.
      * Mecha (sombra): indica el punto más alto y más bajo.
      * Color: dirección del movimiento.
          - Verde/blanco = alcista
          - Rojo/negro = bajista

    CONCEPTO DE GAP:
    Un gap es un salto en el precio de tal manera que se forma un hueco entre
    una vela y otra. Se da por falta de operaciones en el margen de precios
    que conforman el hueco. Más común en temporalidades bajas (1-2 horas).
    """

    # ================================================================
    # 2. PATRONES DE VELAS (RESUMEN DE LOS MANUALES)
    # ================================================================
    PATRONES_BAJISTAS = """
    PATRONES BAJISTAS (de continuación o reversión)
    =================================================================
    1. Envolvente Bajista (Bearish Engulfing) - Reversión. Efectividad: ALTA
       Vela alcista seguida de una vela bajista que envuelve por completo el
       cuerpo de la primera.

    2. Lápida o Bearish DOJI (Gravestone Doji) - Continuidad/Reversión. Efectividad: MEDIA-ALTA
       Vela con gran mecha superior y pequeño cuerpo en la parte inferior.

    3. Hombre Colgado (Hanging Man) - Continuidad/Reversión. Efectividad: ALTA
       Mecha inferior dos veces más grande que el cuerpo (cuerpo = 1/3 del patrón).

    4. Estrella Fugaz (Shooting Star) - Reversión. Efectividad: BAJA-MEDIA
       Similar al hombre colgado, con la mecha en la parte superior.

    5. Estrella del Atardecer (Evening Star) - Reversión. Efectividad: ALTA
       Tres velas: alcista grande, indecisión, bajista que envuelve >50% de la primera.

    6. Cubierta de Nube Oscura (Dark Cloud Cover) - Reversión. Efectividad: ALTA
       Vela alcista con gran cuerpo, pequeño gap alcista, vela bajista que
       cierra como mínimo el 50% del cuerpo alcista.

    7. Harami Bajista - Reversión. Efectividad: BAJA
       Vela alcista grande seguida de pequeña vela bajista que abre por
       debajo del cierre anterior.

    8. Tres Cuervos Negros (Three Black Crows) - Reversión. Efectividad: ALTA
       Conjunto de tres velas bajistas con cuerpos de gran tamaño.

    9. Lápida Doji (Gravestone Doji) - Reversión. Efectividad: MODERADA
       Vela alcista el día anterior, abre con gap, forma un doji con
       gran sombra superior.

    10. Tri Star Bajista - Reversión. Efectividad: MEDIA
        Tres dojis consecutivos, señal de agotamiento.
    """

    PATRONES_ALCISTAS = """
    PATRONES ALCISTAS (de continuación o reversión)
    =================================================================
    1. Envolvente Alcista (Bullish Engulfing) - Reversión. Efectividad: ALTA
       Vela bajista seguida de vela alcista que envuelve por completo el cuerpo.

    2. Libélula o Bullish DOJI (Dragonfly Doji) - Continuidad/Reversión. Efectividad: MEDIA-ALTA
       Vela con gran mecha inferior y pequeño cuerpo en su parte superior.

    3. Martillo (Hammer) - Continuidad/Reversión. Efectividad: ALTA
       Mecha inferior dos veces más grande que el cuerpo.

    4. Martillo Invertido (Inverted Hammer) - Reversión. Efectividad: BAJA-MEDIA
       Mismo aspecto que el martillo, con el cuerpo en la parte inferior.

    5. Estrella del Amanecer (Morning Star) - Reversión. Efectividad: ALTA
       Tres velas: bajista grande, indecisión, alcista que envuelve >50% de la primera.

    6. Perforación (Piercing Line) - Reversión. Efectividad: ALTA
       Vela bajista grande, pequeño gap bajista, vela alcista que cierra
       sobre el 50% del cuerpo de la primera.

    7. Harami Alcista - Reversión. Efectividad: BAJA
       Vela bajista grande seguida de pequeña vela alcista que abre por
       encima del cierre anterior.

    8. Tres Soldados Blancos (Three White Soldiers) - Reversión. Efectividad: ALTA
       Tres velas alcistas de gran tamaño, continuación alcista.

    9. Kicking Bullish - Reversión. Efectividad: MUY ALTA
       Marubozu bajista seguido de marubozu alcista con gap.
    """

    PATRONES_NEUTRALES = """
    PATRONES NEUTRALES (de indecisión)
    =================================================================
    1. Doji - Indecisión. Efectividad: ALTA (en zonas extremas)
       Apertura y cierre iguales. El color no importa. Si aparece en tendencia
       pronunciada y en fase madura, puede advertir agotamiento.

    2. Doji de Piernas Largas (Long Legged Doji) - Indecisión. Efectividad: ALTA
       Doji con mechas superior e inferior muy largas. Indica indecisión
       mayor que el doji clásico.

    3. Spinning Top / Peonza - Indecisión. Efectividad: BAJA
       Cuerpo pequeño con mechas pequeñas. Indica equilibrio entre oferta
       y demanda. Símbolo de que "el mercado se está quedando sin resuello".

    4. High Wave (Vela de Onda Alta) - Indecisión. Efectividad: MEDIA
       Pequeño cuerpo blanco o negro con sombras muy largas. Indica que
       "el mercado ha perdido el sentido de la orientación".
    """

    MARUBOZUS = """
    MARUBOZUS (velas de cuerpo pleno)
    =================================================================
    - White Marubozu (Vela Blanca Marubozu) - Confirmación alcista.
      Sin sombras. Apertura = mínimo, cierre = máximo. Control total alcista.

    - Black Marubozu (Vela Negra Marubozu) - Confirmación bajista.
      Sin sombras. Apertura = máximo, cierre = mínimo. Control total bajista.

    - White Closing Marubozu - Cierre en máximo, sombra inferior pequeña.
    - Black Closing Marubozu - Cierre en mínimo, sombra superior pequeña.
    - White Opening Marubozu - Apertura en mínimo, sombra superior.
    - Black Opening Marubozu - Apertura en máximo, sombra inferior.
    """

    # ================================================================
    # 3. ANÁLISIS TÉCNICO - TEORÍA DE DOW
    # ================================================================
    TEORIA_DOW = """
    TEORÍA DE DOW (Charles Henry Dow)
    =================================================================
    Dow era un periodista que tras llevar años comentando el mercado instauró
    una de las teorías más importantes del análisis técnico.

    SEIS PRINCIPIOS:
    1. Las Medias lo descuentan todo.
    2. Los mercados tienen tres tendencias:
       a) Primaria o principal: > 1 año (largo plazo)
       b) Secundaria o intermedia: 3 semanas a meses (medio plazo)
          Suele corregir entre 1/3 y 2/3 del avance o retroceso principal.
       c) Terciaria: < 3 semanas (corto plazo). Día a día clave.
    3. Las tendencias primarias tienen tres fases:
       - Tendencia alcista: Acumulación → Expansión → Agotamiento
       - Tendencia bajista: Distribución → Pánico → Agotamiento
    4. Las medias deben confirmarse entre ellas.
    5. El volumen de contratación debe acompañar a la tendencia.
    6. Las tendencias son vigentes hasta que son confirmadas las figuras
       de cambio.
    """

    ONDAS_ELLIOT = """
    ONDAS DE ELLIOT
    =================================================================
    Miles de gestores institucionales usan este principio. Desde los 80 se
    introdujeron elementos como el análisis temporal para indicar el final de
    pautas de impulso y correctivas.

    REGLAS:
    1. La Onda 2 nunca retrocede más allá del comienzo de la Onda 1.
    2. La Onda 3 nunca es la más corta.
    3. La Onda 4 no se solapa con la Onda 1.

    ESTRUCTURA:
    - Movimiento impulsivo: 5 ondas en dirección de la tendencia principal.
    - Movimiento correctivo: 3 ondas (a, b, c) en dirección contraria.

    RELACIÓN CON FIBONACCI:
    Una corrección que alcanza el 61.8% de retroceso es un punto donde el
    mercado suele girarse, o completará el retroceso completo hasta el inicio.

    APLICACIÓN:
    Cuando la Onda 3 es la más larga, la Onda 5 suele terminar con la misma
    longitud que la Onda 1. Un fallo en el recuento activa una señal clara
    de Stop Loss.
    """

    SOPORTES_RESISTENCIAS = """
    SOPORTES Y RESISTENCIAS
    =================================================================
    SOPORTE: Zona por debajo del mercado donde la fuerza de la demanda
    supera a la fuerza de la oferta, deteniendo el movimiento bajista.

    RESISTENCIA: Zona por encima del mercado donde la fuerza de la oferta
    supera a la de la demanda, deteniendo el movimiento alcista.

    CARACTERÍSTICAS:
    - El mercado no se detiene en un precio concreto, sino en torno a una zona.
    - La fortaleza es mayor cuantas más veces haya actuado con eficacia.
    - Los números redondos suelen ser zonas de soporte y resistencia.
    - Un soporte roto sirve como resistencia y viceversa.
    """

    FIGURAS_CHARTISTAS = """
    FIGURAS CHARTISTAS
    =================================================================
    FIGURAS DE CONTINUIDAD:
    - Banderín / Bandera: tras periodos de subidas/bajadas rápidas. Fiable.
    - Cuña: ambas líneas con misma dirección pero distinta pendiente.
    - Canal lateral.

    FIGURAS DE CAMBIO DE TENDENCIA:
    - Suelo/Techo redondeado (curva en U).
    - Triángulo expansivo.
    - Doble techo / Doble suelo.
    - Hombro-Cabeza-Hombro (HCH / HCHi).
    - Tres Montañas Top.

    OBJETIVO:
    Para bandera/canal lateral: proyección del ancho del canal.
    Para banderín: proyección de la parte más ancha de la cuña.
    """

    # ================================================================
    # 4. INDICADORES TÉCNICOS
    # ================================================================
    INDICADORES = """
    INDICADORES TÉCNICOS
    =================================================================
    1. MEDIAS MÓVILES (EMAs): Suavizan el precio. Cruces 9/21 son señales
       a corto plazo; cruces 50/200 (Golden Cross / Death Cross) son a largo plazo.

    2. RSI (Relative Strength Index): Mide sobrecompra/sobreventa.
       - RSI > 70: sobrecomprado → posible venta
       - RSI < 30: sobrevendido → posible compra
       Divergencias RSI vs precio son señales potentes.

    3. MACD: Mide momentum.
       - Histograma positivo creciente: momentum alcista
       - Histograma negativo creciente: momentum bajista
       Cruce de la línea MACD con la señal es un trigger.

    4. BANDAS DE BOLLINGER: Mide volatilidad.
       - Precio toca banda inferior: rebote alcista
       - Precio toca banda superior: rebote bajista
       - Bandas expandiéndose: alta volatilidad
       - Bandas contrayéndose: baja volatilidad (esperar ruptura)
       La distancia entre bandas indica la volatilidad.

    5. ATR (Average True Range): Mide la volatilidad promedio.
       Útil para dimensionar el stop loss.

    6. ADX: Mide la fuerza de la tendencia (no la dirección).
       ADX > 25: tendencia fuerte; ADX < 20: sin tendencia.

    7. ESTOCÁSTICO: %K y %D en rango 0-100.
       - %K > 80: sobrecomprado
       - %K < 20: sobrevendido
       Cruce de %K sobre %D en zona sobrevendida = señal de compra.

    8. FIBONACCI: Retrocesos más importantes:
       61.8% (proporción áurea) - EL MÁS CONFIABLE
       50.0% (mitad del movimiento)
       38.2% (1 - 0.618)
       100% (retroceso completo)
       Zona crítica: 33% a 38.2% y 61.8% a 67%.
    """

    # ================================================================
    # 5. GESTIÓN DE CAPITAL
    # ================================================================
    GESTION_CAPITAL = """
    GESTIÓN DE CAPITAL (lo más importante del trading)
    =================================================================
    "La gestión del capital no puede convertir un sistema perdedor en ganador,
    pero pone al descubierto los beneficios de un sistema ganador a la vez
    que reducen las pérdidas en los períodos difíciles."
    - Manual de Opciones Binarias (Tesis UNICEN)

    PRINCIPIOS:
    1. No es posible controlar a priori el resultado de una operación,
       pero sí la cantidad a arriesgar.
    2. Con buena gestión se puede multiplicar el resultado neto.
    3. El beneficio NO es directamente proporcional al riesgo.
    4. Cualquier especulador experimentado prefiere un sistema mediocre con
       buena gestión que un sistema bueno sin gestión.

    REGLAS PRÁCTICAS:
    - Riesgo por operación: 1-3% del capital.
    - Stop Loss diario: 5-10% del capital.
    - Take Profit diario: 10-20% del capital.
    - Máximo de Martingale: 2-3 niveles.
    - Reducir tamaño tras rachas de pérdidas.
    - Criterio de Kelly simplificado para dimensionar posición.

    MERCADO EFICIENTE:
    La teoría del mercado eficiente dice que es imposible ganar dinero, pero
    parte del supuesto incorrecto de que los inversores son racionales. La
    existencia de traders que ganan consistentemente demuestra que el mercado
    no es 100% eficiente y tiene ineficiencias aprovechables.
    """

    # ================================================================
    # 6. OPCIONES BINARIAS - CONCEPTOS
    # ================================================================
    OPCIONES_BINARIAS = """
    OPCIONES BINARIAS - CONCEPTOS CLAVE
    =================================================================
    - Es un tipo de opción donde la rentabilidad es fija o nada.
    - "In the money" = especula correctamente → beneficio fijo (hasta 95%).
    - "Out the money" = especula incorrectamente → pérdida total.
    - Tiempo de caducidad: 60 segundos, 5 minutos, 15 minutos, etc.
    - Las opciones son binarias porque solo hay dos resultados posibles.

    PARES DE DIVISAS PRINCIPALES:
    - EURUSD "Euro"           - GBPUSD "Cable"
    - USDJPY "Dollar Yen"     - USDCHF "Swissy"
    - USDCAD "Dollar Canada"  - AUDUSD "Aussie Dollar"
    - EURGBP, EURJPY, EURCHF, GBPCHF, GBPJPY, CHFJPY

    ¿POR QUÉ AL BRÓKER LE INTERESA QUE EL TRADER GANE?
    Los brókers quieren traders con porcentaje de ganancia creciente para
    que sigan operando y eleven sus rangos de inversión. Mientras más opera
    el trader, más gana el bróker.
    """

    # ================================================================
    # 7. ESTRATEGIAS DE LA TESIS UNICEN
    # ================================================================
    ESTRATEGIAS_TESIS = """
    ESTRATEGIAS DE INVERSIÓN EN OPCIONES BINARIAS
    =================================================================
    De la tesis UNICEN (Píngaro, 2015):

    1. TÉCNICA BETWEEN:
       Realizar dos inversiones simultáneas con una pequeña diferencia de
       precio, de manera que ambas cubran sus pérdidas mutuamente.
       Calcula una combinación de apuestas que maximice la probabilidad de
       ganancia.

    2. MULTIPLICACIONES SUCESIVAS (Martingale controlado):
       Si pierdes, multiplicar la siguiente apuesta por un factor constante.
       El riesgo es que una racha larga de pérdidas puede vaciar la cuenta.
       Por eso se limita a 2-3 niveles máximo.

    3. BACKTRACKING:
       Algoritmo de búsqueda exhaustiva que prueba todas las combinaciones
       de apuestas para encontrar la configuración óptima.

    4. TEORÍA DE JUEGOS:
       Estrategia maxmin: elegir la estrategia que maximice la ganancia mínima.
       Estrategia minmax: elegir la estrategia que minimice la pérdida máxima.
       En juegos de suma cero, si maxmin = minmax, hay un "punto de silla".

    CONCLUSIÓN DE LA TESIS:
    La técnica de multiplicaciones sucesivas (Martingale limitado) combinada
    con gestión de capital es la mejor opción para opciones binarias.
    """

    # ================================================================
    # 8. PRODUCTOS FINANCIEROS
    # ================================================================
    PRODUCTOS_FINANCIEROS = """
    PRODUCTOS FINANCIEROS (Admiral Markets)
    =================================================================
    - FOREX: Mercado de divisas. 24/5. Más líquido del mundo. Apalancamiento opcional.
    - ETFs: Fondos cotizados. Operativa alcista y bajista. Poca transparencia.
    - FUTUROS: Con vencimiento. Apalancamiento obligatorio. Comisiones elevadas.
    - OPCIONES: Con vencimiento. Replican un activo. Transparencia total.
    - ACCIONES: Solo alcista. Comisiones elevadas. Sin apalancamiento.
    - CFDs: Operativa alcista y bajista. Sin vencimiento. Apalancamiento opcional.
      Comisiones bajas. Vehículo ideal para Forex.

    VENTAJAS DEL CFD:
    - Apalancamiento (fraccionar la inversión).
    - Sin comisiones de compra/venta.
    - Sin vencimiento.
    - Posibilidad de operativa corta.
    """

    @classmethod
    def obtener_resumen_completo(cls) -> str:
        """Retorna todo el conocimiento integrado en un solo string (útil para mostrar al usuario)."""
        partes = [
            cls.INTRO_VELAS,
            cls.PATRONES_BAJISTAS,
            cls.PATRONES_ALCISTAS,
            cls.PATRONES_NEUTRALES,
            cls.MARUBOZUS,
            cls.TEORIA_DOW,
            cls.ONDAS_ELLIOT,
            cls.SOPORTES_RESISTENCIAS,
            cls.FIGURAS_CHARTISTAS,
            cls.INDICADORES,
            cls.GESTION_CAPITAL,
            cls.OPCIONES_BINARIAS,
            cls.ESTRATEGIAS_TESIS,
            cls.PRODUCTOS_FINANCIEROS,
        ]
        return "\n".join(partes)

    @classmethod
    def obtener_seccion(cls, nombre: str) -> str:
        """Obtiene una sección específica por nombre."""
        mapa = {
            'velas': cls.INTRO_VELAS,
            'bajistas': cls.PATRONES_BAJISTAS,
            'alcistas': cls.PATRONES_ALCISTAS,
            'neutrales': cls.PATRONES_NEUTRALES,
            'marubozus': cls.MARUBOZUS,
            'dow': cls.TEORIA_DOW,
            'elliot': cls.ONDAS_ELLIOT,
            'soportes': cls.SOPORTES_RESISTENCIAS,
            'figuras': cls.FIGURAS_CHARTISTAS,
            'indicadores': cls.INDICADORES,
            'capital': cls.GESTION_CAPITAL,
            'opciones': cls.OPCIONES_BINARIAS,
            'estrategias': cls.ESTRATEGIAS_TESIS,
            'productos': cls.PRODUCTOS_FINANCIEROS,
        }
        return mapa.get(nombre, "")


# Singleton para uso global
_INSTANCIA = None

def obtener_conocimiento() -> BaseConocimiento:
    """Retorna la instancia singleton de la base de conocimiento."""
    global _INSTANCIA
    if _INSTANCIA is None:
        _INSTANCIA = BaseConocimiento()
    return _INSTANCIA

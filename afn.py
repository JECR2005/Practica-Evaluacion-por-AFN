"""
==============================================================
  Programa: Evaluación de Cadenas por AFN
  Materia : Lenguajes y Autómatas
  Teoría  : Función de transición extendida ʃ' sobre cadenas
==============================================================

Definiciones implementadas:
  - AFN M = (Q, Σ, q0, F, ʃ)
  - ʃ'(q, ε) = {q}                                  (propiedad 1)
  - ʃ'(q, wa) = ʃ(ʃ'(q, w), a)  ∀a ∈ Σ, w ∈ Σ*   (propiedad 2)
  - ʃ(P, a) = ⋃_{q ∈ P} ʃ(q, a)                   (propiedad 3)
  - w es aceptada ⟺ ʃ'(q0, w) ∩ F ≠ ∅
"""

import sys

# Forzar salida UTF-8 en Windows para caracteres como ʃ, ε, ═, ✅, etc.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ─────────────────────────────────────────────────────────────
#  Clase AFN
# ─────────────────────────────────────────────────────────────
class AFN:
    """
    Autómata Finito No Determinista.

    Parámetros
    ----------
    estados   : set  – conjunto Q de estados
    alfabeto  : set  – conjunto Σ de símbolos
    q0        : str  – estado inicial q0
    finales   : set  – conjunto F de estados de aceptación
    delta     : dict – función de transición ʃ: (estado, símbolo) → frozenset(estados)
                       Formato: {(estado, símbolo): {estados_destino}}
    """

    def __init__(self, estados: set, alfabeto: set, q0: str,
                 finales: set, delta: dict):
        self.Q  = estados
        self.S  = alfabeto          # Σ  (sigma)
        self.q0 = q0
        self.F  = finales
        self.d  = {k: frozenset(v) for k, v in delta.items()}  # ʃ

    # ----------------------------------------------------------
    # Propiedad 3: ʃ(P, a) = ⋃_{q ∈ P} ʃ(q, a)
    # ----------------------------------------------------------
    def delta_conjunto(self, P: frozenset, simbolo: str) -> frozenset:
        """Aplica ʃ a un conjunto de estados P sobre el símbolo 'a'."""
        resultado = set()
        for q in P:
            destinos = self.d.get((q, simbolo), frozenset())
            resultado |= destinos
        return frozenset(resultado)

    # ----------------------------------------------------------
    # ʃ' extendida: transición desde un ESTADO sobre una CADENA
    # ----------------------------------------------------------
    def delta_prima(self, q: str, cadena: str) -> frozenset:
        """
        Calcula ʃ'(q, w) de forma recursiva:
          ʃ'(q, ε) = {q}                              (propiedad 1)
          ʃ'(q, wa) = ʃ(ʃ'(q, w), a)                 (propiedad 2)
        """
        if cadena == "":                       # Propiedad 1
            return frozenset({q})

        w = cadena[:-1]                        # prefijo w
        a = cadena[-1]                         # último símbolo a

        P = self.delta_prima(q, w)             # ʃ'(q, w)
        return self.delta_conjunto(P, a)       # ʃ(P, a)   – Propiedad 2 + 3

    # ----------------------------------------------------------
    # Evaluación de cadena completa (desde q0)
    # ----------------------------------------------------------
    def evaluar(self, cadena: str, verbose: bool = True) -> bool:
        """
        Evalúa si la cadena 'w' es aceptada por el AFN.
        Devuelve True si ʃ'(q0, w) ∩ F ≠ ∅.
        """
        if verbose:
            print(f"\n{'═'*60}")
            print(f"  Cadena evaluada : \"{cadena}\"")
            print(f"  Estado inicial  : {self.q0}")
            print(f"  Estados finales : {self.F}")
            print(f"{'─'*60}")

        # Procesar símbolo a símbolo mostrando cada paso
        estados_actuales = frozenset({self.q0})

        if verbose and cadena == "":
            print(f"  ε (cadena vacía): estados actuales = {set(estados_actuales)}")
        
        for i, simbolo in enumerate(cadena):
            prefijo   = cadena[:i+1]
            nuevos    = self.delta_conjunto(estados_actuales, simbolo)

            if verbose:
                print(f"  ʃ'(q0, \"{prefijo}\") = {set(nuevos) if nuevos else '∅'}"
                      f"   [procesando símbolo '{simbolo}']")
            estados_actuales = nuevos

        # Resultado final: ʃ'(q0, w)
        estados_finales_alcanzados = estados_actuales & self.F

        if verbose:
            print(f"{'─'*60}")
            print(f"  ʃ'(q0, w) = {set(estados_actuales) if estados_actuales else '∅'}")
            print(f"  ʃ'(q0, w) ∩ F = {set(estados_finales_alcanzados) if estados_finales_alcanzados else '∅'}")

        aceptada = bool(estados_finales_alcanzados)

        if verbose:
            resultado = "✅ ACEPTADA" if aceptada else "❌ RECHAZADA"
            print(f"  Resultado       : {resultado}")
            print(f"{'═'*60}")

        return aceptada


# ─────────────────────────────────────────────────────────────
#  Funciones auxiliares de menú
# ─────────────────────────────────────────────────────────────

def mostrar_tabla_transicion(afn: AFN):
    """Imprime la tabla de transición del AFN."""
    simbolos = sorted(afn.S)
    estados  = sorted(afn.Q)
    col_w    = 18

    print(f"\n{'─'*60}")
    print("  TABLA DE TRANSICIÓN ʃ(q, a)")
    print(f"{'─'*60}")

    # Encabezado
    header = f"  {'Estado':<12}" + "".join(f"{s:^{col_w}}" for s in simbolos)
    print(header)
    print(f"  {'─'*12}" + "─"*(col_w * len(simbolos)))

    for q in estados:
        marca = " (F)" if q in afn.F else ("(q0)" if q == afn.q0 else "    ")
        fila  = f"  {q:<6}{marca:<8}"
        for s in simbolos:
            destinos = afn.d.get((q, s), frozenset())
            celda    = "{" + ",".join(sorted(destinos)) + "}" if destinos else "∅"
            fila    += f"{celda:^{col_w}}"
        print(fila)
    print(f"{'─'*60}")


def ingresar_afn_manual() -> AFN:
    """Guía al usuario para ingresar un AFN de forma interactiva."""
    print("\n  Ingrese los componentes del AFN:")
    
    estados  = set(input("  Estados Q (separados por coma, ej: q0,q1,q2): ").replace(" ","").split(","))
    alfabeto = set(input("  Alfabeto Σ (separados por coma, ej: a,b): ").replace(" ","").split(","))
    q0       = input("  Estado inicial q0: ").strip()
    finales  = set(input("  Estados finales F (separados por coma): ").replace(" ","").split(","))

    print("\n  Ingrese las transiciones ʃ(estado, símbolo) → {estados destino}")
    print("  Deje en blanco si no hay transición. Escriba 'fin' para terminar.")

    delta = {}
    for q in sorted(estados):
        for s in sorted(alfabeto):
            entrada = input(f"    ʃ({q}, {s}) = ").strip()
            if entrada.lower() == "fin":
                return AFN(estados, alfabeto, q0, finales, delta)
            if entrada:
                destinos = set(entrada.replace(" ","").split(","))
                delta[(q, s)] = destinos

    return AFN(estados, alfabeto, q0, finales, delta)


# ─────────────────────────────────────────────────────────────
#  AFN definido a partir del grafo de la práctica
#  Q  = {q0, q1, q2}   Σ = {0, 1}
#  q0 inicial           F = {q1, q2}
#
#  Tabla de transición ʃ:
#    ʃ(q0, 0) = {q1}
#    ʃ(q0, 1) = {q0}
#    ʃ(q1, 0) = {q0}
#    ʃ(q1, 1) = {q2}
#    ʃ(q2, 0) = {q2}
#    ʃ(q2, 1) = {q0, q1, q2}   ← no-determinismo
# ─────────────────────────────────────────────────────────────
def afn_del_grafo() -> AFN:
    estados  = {"q0", "q1", "q2"}
    alfabeto = {"0", "1"}
    q0       = "q0"
    finales  = {"q1", "q2"}
    delta    = {
        ("q0", "0"): {"q1"},
        ("q0", "1"): {"q0"},
        ("q1", "0"): {"q0"},
        ("q1", "1"): {"q2"},
        ("q2", "0"): {"q2"},
        ("q2", "1"): {"q0", "q1", "q2"},
    }
    return AFN(estados, alfabeto, q0, finales, delta)


# ─────────────────────────────────────────────────────────────
#  Punto de entrada
# ─────────────────────────────────────────────────────────────
def main():
    # ── Cargar el AFN del grafo automáticamente ──────────────
    afn = afn_del_grafo()

    # ── Encabezado ───────────────────────────────────────────
    print("\n" + "═"*60)
    print("    EVALUADOR DE CADENAS POR AFN")
    print("    Lenguajes y Autómatas")
    print("═"*60)
    print("  AFN cargado de la práctica:")
    print("    Q  = {q0, q1, q2}")
    print("    Σ  = {0, 1}")
    print("    q0 = q0  (estado inicial)")
    print("    F  = {q1, q2}  (estados de aceptación)")
    mostrar_tabla_transicion(afn)

    # ── Bucle de evaluación ──────────────────────────────────
    while True:
        print("\n" + "─"*60)
        print("  Opciones:")
        print("  [e] Evaluar una cadena")
        print("  [0] Salir")
        print("─"*60)
        opcion = input("  Selección: ").strip().lower()

        # ── Evaluar cadena individual ─────────────────────────
        if opcion == "e":
            entrada = input("\n  Ingrese la cadena w (Enter = cadena vacía ε): ").strip()
            cadena  = "" if entrada == "" else entrada
            afn.evaluar(cadena, verbose=True)

        # ── Salir ─────────────────────────────────────────────
        elif opcion == "0":
            print("\n  Programa terminado. ¡Hasta luego!\n")
            break

        else:
            print("  ⚠️  Opción no válida. Ingrese 'e' o '0'.")


if __name__ == "__main__":
    main()


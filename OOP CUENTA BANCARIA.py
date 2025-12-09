# =========================================================
# Sistema de Cajero Automático orientado a objetos (OOP)
# - Herencia: Jerarquía de cuentas
# - Polimorfismo: Métodos sobrescritos según el tipo de cuenta
# - Encapsulación: Atributos privados con getters y setters
# - Menú interactivo con opciones y manejo de errores (try/except)
# =========================================================

# -------------------------
# Superclase: CuentaBancaria
# -------------------------
class CuentaBancaria:
    def __init__(self, titular, saldo):
        # Encapsulación mediante atributos privados:
        # __titular y __saldo no se pueden acceder directamente desde fuera.
        self.__titular = titular
        self.__saldo = saldo

    # La función "monto" es la primera función definida tal como solicitaste.
    # Su objetivo es validar y normalizar cantidades de dinero para operaciones.
    def monto(self, valor):
        """
        Valida el monto de operación:
        - Debe ser numérico (int/float).
        - Debe ser mayor que 0.
        Retorna el valor en float si es válido; de lo contrario levanta ValueError.
        """
        if not isinstance(valor, (int, float)):
            raise ValueError("El monto debe ser numérico.")
        if valor <= 0:
            raise ValueError("El monto debe ser mayor que cero.")
        return float(valor)

    # -------------------------
    # Getters y Setters (encapsulación)
    # -------------------------
    def get_titular(self):
        return self.__titular

    def set_titular(self, titular):
        if not titular or not isinstance(titular, str):
            raise ValueError("El titular debe ser un texto no vacío.")
        self.__titular = titular

    def get_saldo(self):
        return self.__saldo

    def set_saldo(self, saldo):
        # Permitimos saldo negativo si la subclase lo autoriza,
        # aquí solo validamos que sea numérico.
        if not isinstance(saldo, (int, float)):
            raise ValueError("El saldo debe ser numérico.")
        self.__saldo = float(saldo)

    # -------------------------
    # Métodos básicos
    # -------------------------
    def depositar(self, valor):
        """
        Deposita dinero:
        - Usa self.monto(valor) para validar.
        - Suma al saldo actual.
        """
        cantidad = self.monto(valor)
        self.set_saldo(self.get_saldo() + cantidad)
        return f"Depósito de {cantidad:.2f} realizado. Saldo: {self.get_saldo():.2f}"

    def retirar(self, valor):
        """
        Retira dinero (comportamiento base):
        - Valida monto.
        - Verifica fondos suficientes.
        - Resta del saldo.
        Este método será polimórfico (sobrescrito) por subclases.
        """
        cantidad = self.monto(valor)
        if cantidad <= self.get_saldo():
            self.set_saldo(self.get_saldo() - cantidad)
            return f"Retiro de {cantidad:.2f} realizado. Saldo: {self.get_saldo():.2f}"
        else:
            return "Fondos insuficientes."

    def simular_prestamo(self, monto_pedido, tasa_anual, meses):
        """
        Simulación de préstamo (comportamiento base):
        - Calcula cuota mensual con interés compuesto típico de préstamos.
        Fórmula cuota: P * r / (1 - (1 + r)^-n)
        Donde:
        - P: monto del préstamo
        - r: tasa mensual = tasa_anual/12
        - n: cantidad de meses
        Retorna un dict con detalles.
        """
        P = self.monto(monto_pedido)
        r = float(tasa_anual) / 12.0
        n = int(meses)
        if r <= 0 or n <= 0:
            raise ValueError("Tasa anual y meses deben ser mayores que cero.")
        cuota = P * r / (1 - (1 + r) ** (-n))
        total = cuota * n
        intereses = total - P
        return {
            "titular": self.get_titular(),
            "monto": round(P, 2),
            "tasa_anual": tasa_anual,
            "meses": n,
            "cuota_mensual": round(cuota, 2),
            "total_a_pagar": round(total, 2),
            "intereses": round(intereses, 2),
        }


# -------------------------
# Subclase: CuentaAhorro
# -------------------------
class CuentaAhorro(CuentaBancaria):
    def __init__(self, titular, saldo, tasa_interes):
        super().__init__(titular, saldo)
        # Encapsulamos la tasa de interés de la cuenta de ahorro
        self.__tasa_interes = float(tasa_interes)

    # Getters y Setters propios
    def get_tasa_interes(self):
        return self.__tasa_interes

    def set_tasa_interes(self, tasa):
        if tasa < 0:
            raise ValueError("La tasa de interés no puede ser negativa.")
        self.__tasa_interes = float(tasa)

    # Polimorfismo: redefinimos retirar con una comisión por operación (2%)
    def retirar(self, valor):
        cantidad = self.monto(valor)
        comision = cantidad * 0.02
        total = cantidad + comision
        if total <= self.get_saldo():
            self.set_saldo(self.get_saldo() - total)
            return (
                f"Retiro de {cantidad:.2f} con comisión {comision:.2f}. "
                f"Saldo: {self.get_saldo():.2f}"
            )
        else:
            return "Fondos insuficientes considerando comisión."

    # Polimorfismo: la simulación de préstamo puede ofrecer un descuento en tasa
    def simular_prestamo(self, monto_pedido, tasa_anual, meses):
        # Bonificación para clientes de ahorro: -0.5% anual
        tasa_bonificada = max(tasa_anual - 0.005, 0.0001)
        return super().simular_prestamo(monto_pedido, tasa_bonificada, meses)


# -------------------------
# Subclase: CuentaCorriente
# -------------------------
class CuentaCorriente(CuentaBancaria):
    def __init__(self, titular, saldo, limite_descubierto):
        super().__init__(titular, saldo)
        # Encapsulamos el límite de descubierto
        self.__limite_descubierto = float(limite_descubierto)

    # Getters y Setters propios
    def get_limite_descubierto(self):
        return self.__limite_descubierto

    def set_limite_descubierto(self, limite):
        if limite < 0:
            raise ValueError("El límite de descubierto no puede ser negativo.")
        self.__limite_descubierto = float(limite)

    # Polimorfismo: permite retiro superando el saldo hasta el límite de descubierto
    def retirar(self, valor):
        cantidad = self.monto(valor)
        disponible = self.get_saldo() + self.get_limite_descubierto()
        if cantidad <= disponible:
            self.set_saldo(self.get_saldo() - cantidad)
            estado = (
                "en descubierto"
                if self.get_saldo() < 0
                else "sin descubierto"
            )
            return (
                f"Retiro de {cantidad:.2f} realizado. Saldo: {self.get_saldo():.2f} "
                f"({estado}, límite {self.get_limite_descubierto():.2f})"
            )
        else:
            return "Límite de descubierto excedido."

    # Polimorfismo: la simulación de préstamo puede aplicar una tasa mayor
    def simular_prestamo(self, monto_pedido, tasa_anual, meses):
        # Los clientes de corriente pagan +0.5% anual por riesgo
        tasa_ajustada = tasa_anual + 0.005
        return super().simular_prestamo(monto_pedido, tasa_ajustada, meses)


# -------------------------
# Clase: CajeroAutomatico
# -------------------------
class CajeroAutomatico:
    def __init__(self, cuenta):
        """
        Recibe una instancia de cuenta (CuentaBancaria o cualquier subclase).
        Esto permite polimorfismo: el cajero llama métodos sin conocer el tipo exacto.
        """
        self.__cuenta = cuenta

    # Getter y Setter de la cuenta para poder cambiar el usuario actual
    def get_cuenta(self):
        return self.__cuenta

    def set_cuenta(self, cuenta):
        if not isinstance(cuenta, CuentaBancaria):
            raise TypeError("La cuenta debe ser una instancia de CuentaBancaria.")
        self.__cuenta = cuenta

    # Menú interactivo con manejo de errores usando try/except
    def menu(self):
        """
        Menú principal del cajero.
        Opciones:
        1. Consultar saldo
        2. Depositar
        3. Retirar
        4. Simular préstamo
        5. Salir
        """
        while True:
            print("\n=== Cajero Automático ===")
            print(f"Titular: {self.get_cuenta().get_titular()}")
            print("1. Consultar saldo")
            print("2. Depositar")
            print("3. Retirar")
            print("4. Simular préstamo")
            print("5. Salir")

            try:
                opcion = int(input("Seleccione una opción: ").strip())
            except ValueError:
                print("Entrada inválida. Debe ingresar un número del 1 al 5.")
                continue

            if opcion == 1:
                # Consultar saldo
                print(f"Saldo actual: {self.get_cuenta().get_saldo():.2f}")

            elif opcion == 2:
                # Depositar con try/except para validar monto
                try:
                    valor = float(input("Monto a depositar: ").strip())
                    mensaje = self.get_cuenta().depositar(valor)
                    print(mensaje)
                except ValueError as e:
                    print(f"Error en depósito: {e}")

            elif opcion == 3:
                # Retirar con try/except para validar monto y límites
                try:
                    valor = float(input("Monto a retirar: ").strip())
                    mensaje = self.get_cuenta().retirar(valor)
                    print(mensaje)
                except ValueError as e:
                    print(f"Error en retiro: {e}")

            elif opcion == 4:
                # Simular préstamo con try/except para entradas válidas
                try:
                    monto_pedido = float(input("Monto del préstamo: ").strip())
                    tasa_anual = float(
                        input("Tasa anual (ej: 0.30 para 30%): ").strip()
                    )
                    meses = int(input("Cantidad de meses: ").strip())
                    resultado = self.get_cuenta().simular_prestamo(
                        monto_pedido, tasa_anual, meses
                    )
                    print("\n--- Simulación de préstamo ---")
                    print(f"Titular: {resultado['titular']}")
                    print(f"Monto: {resultado['monto']:.2f}")
                    print(f"Tasa anual: {resultado['tasa_anual']:.4f}")
                    print(f"Meses: {resultado['meses']}")
                    print(f"Cuota mensual: {resultado['cuota_mensual']:.2f}")
                    print(f"Total a pagar: {resultado['total_a_pagar']:.2f}")
                    print(f"Intereses: {resultado['intereses']:.2f}")
                except ValueError as e:
                    print(f"Error en simulación: {e}")
                except Exception as e:
                    # Captura genérica de cualquier excepción no prevista
                    print(f"Ocurrió un error inesperado: {e}")

            elif opcion == 5:
                print("Gracias por usar el cajero. ¡Hasta luego!")
                break

            else:
                print("Opción no válida. Elija entre 1 y 5.")


# -------------------------
# Ejecución de ejemplo
# -------------------------
if __name__ == "__main__":
    """
    Creamos diferentes tipos de cuentas para mostrar herencia y polimorfismo.
    Puedes cambiar cuál usar en el cajero para ver comportamientos distintos:
    - CuentaBancaria: comportamiento base
    - CuentaAhorro: comisión en retiro y tasa bonificada en préstamo
    - CuentaCorriente: descubierto en retiro y tasa aumentada en préstamo
    """
    # Ejemplos de cuentas (puedes alternar la cuenta activa)
    cuenta_base = CuentaBancaria("Héctor", 1000)
    cuenta_ahorro = CuentaAhorro("Héctor", 1000, tasa_interes=0.05)
    cuenta_corriente = CuentaCorriente("Héctor", 500, limite_descubierto=300)

    # Selecciona qué cuenta usar en el cajero:
    cajero = CajeroAutomatico(cuenta_ahorro)  # prueba también cuenta_base o cuenta_corriente
    cajero.menu()

"""
# Superclase
class Animal:
    def __init__(self, nombre):
        self.nombre = nombre

    def hacer_sonido(self):
        print("El animal hace un sonido genérico.")

# Subclase que hereda de Animal
class Perro(Animal):
    def hacer_sonido(self):
        print("El perro ladra: ¡Guau guau!")

# Subclase que hereda de Animal
class Gato(Animal):
    def hacer_sonido(self):
        print("El gato maúlla: ¡Miau miau!")

# Uso
animal = Animal("Genérico")
perro = Perro("Firulais")
gato = Gato("Michi")

animal.hacer_sonido()  # El animal hace un sonido genérico.
perro.hacer_sonido()   # El perro ladra: ¡Guau guau!
gato.hacer_sonido()    # El gato maúlla: ¡Miau miau!














"""
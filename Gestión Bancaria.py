# ==============================================================================
# 1. PATRÓN CREACIONAL: SINGLETON
# Objetivo: Asegurar que solo exista una instancia del BankManager.
# ==============================================================================

class SingletonMeta(type):
    """Metaclase que implementa el patrón Singleton."""
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]

class BankManager(metaclass=SingletonMeta):
    """
    Singleton: El punto central de control para la gestión de cuentas.
    Solo puede existir una instancia de BankManager en toda la aplicación.
    """
    def __init__(self):
        # Se inicializa solo una vez debido al SingletonMeta
        self.accounts = {}
        print("BankManager: Inicializado (única instancia garantizada).")

    def create_account(self, account_number, initial_balance):
        """Método de la factoría para crear y registrar una cuenta."""
        if account_number not in self.accounts:
            # Uso de Account (el producto)
            account = Account(account_number, initial_balance)
            self.accounts[account_number] = account
            print(f"Cuenta {account_number} creada con saldo inicial {initial_balance}.")
            return account
        return self.accounts[account_number]

    def get_account(self, account_number):
        return self.accounts.get(account_number)

# ==============================================================================
# 3. PATRÓN DE COMPORTAMIENTO: STRATEGY
# Objetivo: Definir una familia de algoritmos para el retiro.
# ==============================================================================

class WithdrawStrategy:
    """Strategy (Interfaz): Define la interfaz común para el algoritmo de retiro."""
    def withdraw(self, account, amount):
        raise NotImplementedError

class NormalWithdrawal(WithdrawStrategy):
    """Concrete Strategy 1: Retiro normal, no permite saldo negativo."""
    def withdraw(self, account, amount):
        if account.get_balance() >= amount:
            account.balance -= amount
            return True, f"Retiro normal exitoso de {amount}."
        else:
            return False, "Error: Saldo insuficiente para retiro normal."

class OverdraftWithdrawal(WithdrawStrategy):
    """Concrete Strategy 2: Permite sobregiro hasta un límite predefinido (-100)."""
    OVERDRAFT_LIMIT = -100

    def withdraw(self, account, amount):
        if account.get_balance() - amount >= self.OVERDRAFT_LIMIT:
            account.balance -= amount
            return True, f"Retiro con sobregiro exitoso de {amount}. Nuevo saldo: {account.get_balance()}."
        else:
            return False, "Error: Excede el límite de sobregiro."

# ==============================================================================
# 2. PATRÓN ESTRUCTURAL: DECORATOR
# Objetivo: Añadir funcionalidad de notificación a las cuentas de forma dinámica.
# ==============================================================================

class Account:
    """Componente Concreto: La clase base que puede ser decorada."""
    def __init__(self, account_number, balance):
        self.account_number = account_number
        self.balance = balance
        self.strategy = NormalWithdrawal()  # Estrategia por defecto

    def get_balance(self):
        return self.balance

    def set_strategy(self, strategy: WithdrawStrategy):
        """Permite cambiar la estrategia de retiro en tiempo de ejecución (Strategy Pattern)."""
        self.strategy = strategy
        print(f"Estrategia de retiro para cuenta {self.account_number} cambiada a {strategy.__class__.__name__}.")

    def deposit(self, amount):
        self.balance += amount
        return True, f"Depósito de {amount} realizado."

    def withdraw(self, amount):
        """Delega la lógica del retiro a la estrategia actual (Strategy Pattern)."""
        return self.strategy.withdraw(self, amount)

class TransactionDecorator:
    """Decorator (Abstracto): Mantiene una referencia al objeto Componente."""
    def __init__(self, account):
        self._account = account

    # Delega las operaciones esenciales
    def get_balance(self):
        return self._account.get_balance()

    def set_strategy(self, strategy: WithdrawStrategy):
        self._account.set_strategy(strategy)

    # El decorador extiende la funcionalidad de depósito
    def deposit(self, amount):
        success, message = self._account.deposit(amount)
        if success:
            self.notify_user("Depósito", amount)
        return success, message

    # El decorador extiende la funcionalidad de retiro
    def withdraw(self, amount):
        success, message = self._account.withdraw(amount)
        if success:
            self.notify_user("Retiro", amount)
        return success, message

    def notify_user(self, transaction_type, amount):
        """Método 'hook' para ser implementado por Decoradores Concretos."""
        pass


class AlertDecorator(TransactionDecorator):
    """Decorator Concreto: Añade la funcionalidad de notificación por consola."""
    def notify_user(self, transaction_type, amount):
        print(f"*** ALERTA: Notificación de {transaction_type} por {amount}. Saldo actual: {self.get_balance()} ***")

# ==============================================================================
# CÓDIGO CLIENTE: DEMOSTRACIÓN DE LOS PATRONES
# ==============================================================================

def run_bank_operations():
    print("--- 1. Demostración de Singleton (BankManager) ---")
    
    # Intenta obtener dos instancias del BankManager
    manager1 = BankManager()
    manager2 = BankManager()

    # manager1 y manager2 son la MISMA instancia (Singleton)
    if manager1 is manager2:
        print("BankManager es un Singleton: manager1 y manager2 son la misma instancia.")

    print("\n--- 2. Demostración de Builder (Creación de Cuenta) ---")
    # Utilizamos BankManager como una 'Factoría simple' para crear una cuenta (Account)
    account_number = "1001"
    account = manager1.create_account(account_number, 500)
    
    # -------------------------------------------------------------------------
    # 2a. Demostración de Decorator: Envolver la cuenta con una alerta
    # -------------------------------------------------------------------------
    print("\n--- 3. Demostración de Decorator (AlertDecorator) ---")
    
    # La cuenta 'account' se envuelve en el AlertDecorator
    alert_account = AlertDecorator(account)

    # Las llamadas se hacen al decorador
    print("Operación 1: Depósito a través del Decorator:")
    alert_account.deposit(200)
    print(f"Saldo actual de la cuenta {account_number}: {account.get_balance()}")

    # -------------------------------------------------------------------------
    # 2b. Demostración de Strategy: Cambiar la estrategia de retiro
    # -------------------------------------------------------------------------
    print("\n--- 4. Demostración de Strategy (Estrategia de Retiro) ---")

    # Intento de retiro fallido con estrategia por defecto (NormalWithdrawal)
    print("Operación 2: Intento de retiro grande con NormalWithdrawal (Saldo 700):")
    success, msg = alert_account.withdraw(800)
    print(msg)
    
    # Cambiamos la estrategia a OverdraftWithdrawal (Sobregiro)
    alert_account.set_strategy(OverdraftWithdrawal())
    
    # Intento de retiro exitoso con la nueva estrategia (OverdraftWithdrawal)
    print("Operación 3: Retiro grande con OverdraftWithdrawal:")
    success, msg = alert_account.withdraw(800)
    print(msg)

# Ejecutar la demostración
run_bank_operations()
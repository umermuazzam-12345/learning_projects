# ============================================
# OOP & CLASSES - A Guide for JS Developers
# ============================================

# Run this file: python 02_oop_classes.py


# ---- 1. BASIC CLASS (like ES6 class) ----
class Dog:
    # Constructor: __init__ = constructor() in JS
    # 'self' = 'this' in JS (but you must pass it explicitly)
    def __init__(self, name, breed):
        self.name = name      # this.name = name
        self.breed = breed    # this.breed = breed

    # Method (no 'function' keyword needed)
    def bark(self):
        return f"{self.name} says Woof!"

    # String representation (like toString() in JS)
    def __str__(self):
        return f"{self.name} ({self.breed})"


dog1 = Dog("Buddy", "Golden Retriever")
dog2 = Dog("Max", "German Shepherd")

print(dog1.bark())   # "Buddy says Woof!"
print(dog1.name)     # "Buddy" (direct access, no getters needed)
print(dog1)          # "Buddy (Golden Retriever)" — __str__ is called


# ---- 2. CLASS VARIABLES vs INSTANCE VARIABLES ----
# In JS, everything is on 'this'. Python separates them.
class Car:
    # Class variable (shared by ALL instances — like static in JS)
    total_cars = 0

    def __init__(self, brand, model):
        # Instance variables (unique to each object)
        self.brand = brand
        self.model = model
        Car.total_cars += 1  # Access class var via ClassName

    def display(self):
        return f"{self.brand} {self.model}"


car1 = Car("Toyota", "Camry")
car2 = Car("Honda", "Civic")
print(Car.total_cars)  # 2 (shared across all instances)


# ---- 3. INHERITANCE (same concept as JS extends) ----
class Animal:
    def __init__(self, name, sound):
        self.name = name
        self.sound = sound

    def speak(self):
        return f"{self.name} says {self.sound}!"

    def info(self):
        return f"I am {self.name}"


# 'Cat(Animal)' = 'class Cat extends Animal' in JS
class Cat(Animal):
    def __init__(self, name, color):
        # super().__init__() = super() in JS constructor
        super().__init__(name, "Meow")
        self.color = color

    # Override parent method
    def info(self):
        return f"I am {self.name}, a {self.color} cat"


cat = Cat("Whiskers", "orange")
print(cat.speak())  # "Whiskers says Meow!"
print(cat.info())   # "I am Whiskers, a orange cat"

# Check inheritance (like instanceof in JS)
print(isinstance(cat, Cat))     # True
print(isinstance(cat, Animal))  # True


# ---- 4. MULTIPLE INHERITANCE (JS doesn't have this!) ----
class Flyable:
    def fly(self):
        return f"{self.name} is flying!"

class Swimmable:
    def swim(self):
        return f"{self.name} is swimming!"

class Duck(Animal, Flyable, Swimmable):
    def __init__(self, name):
        super().__init__(name, "Quack")


donald = Duck("Donald")
print(donald.speak())  # "Donald says Quack!"
print(donald.fly())    # "Donald is flying!"
print(donald.swim())   # "Donald is swimming!"


# ---- 5. ENCAPSULATION (public, protected, private) ----
# Python doesn't have true private like JS #privateField
# It uses naming conventions instead
class BankAccount:
    def __init__(self, owner, balance):
        self.owner = owner        # Public (like normal JS property)
        self._bank = "MyBank"     # Protected (convention: single _)
        self.__balance = balance  # Private (name mangling: double __)

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
            return f"Deposited ${amount}. New balance: ${self.__balance}"
        return "Invalid amount"

    def withdraw(self, amount):
        if 0 < amount <= self.__balance:
            self.__balance -= amount
            return f"Withdrew ${amount}. New balance: ${self.__balance}"
        return "Insufficient funds"

    def get_balance(self):
        return self.__balance


account = BankAccount("John", 1000)
print(account.owner)          # "John" — public, works fine
print(account._bank)          # "MyBank" — works but shouldn't be accessed
# print(account.__balance)    # ERROR! AttributeError
print(account.get_balance())  # 1000 — access via method
print(account.deposit(500))
print(account.withdraw(200))


# ---- 6. PROPERTIES (getters/setters — like JS get/set) ----
class User:
    def __init__(self, first_name, last_name, age):
        self.first_name = first_name
        self.last_name = last_name
        self._age = age  # Backing field

    # Getter — like 'get fullName()' in JS
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    # Setter — like 'set age(value)' in JS
    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value):
        if value < 0:
            raise ValueError("Age cannot be negative")
        self._age = value


user = User("John", "Doe", 25)
print(user.full_name)  # "John Doe" — accessed like a property, not method()
user.age = 30          # Uses the setter
print(user.age)        # 30
# user.age = -5        # Would raise ValueError!


# ---- 7. STATIC & CLASS METHODS ----
class MathUtils:
    pi = 3.14159

    # Static method — like static method in JS
    # No access to self or cls
    @staticmethod
    def add(a, b):
        return a + b

    # Class method — no JS equivalent
    # Gets the class itself as first argument (cls)
    @classmethod
    def circle_area(cls, radius):
        return cls.pi * radius ** 2

    # Regular instance method for comparison
    def instance_method(self):
        return "I need an instance"


# Static & class methods don't need an instance
print(MathUtils.add(5, 3))          # 8
print(MathUtils.circle_area(5))     # 78.53975


# ---- 8. DUNDER (MAGIC) METHODS ----
# Special methods that let your objects work with Python operators
# Like operator overloading — JS doesn't really have this
class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    # String representation for developers (like console.log)
    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

    # String representation for users (like toString)
    def __str__(self):
        return f"({self.x}, {self.y})"

    # Enable + operator
    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    # Enable == comparison
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    # Enable len()
    def __len__(self):
        return int((self.x ** 2 + self.y ** 2) ** 0.5)


v1 = Vector(3, 4)
v2 = Vector(1, 2)
v3 = v1 + v2           # Uses __add__
print(v3)              # (4, 6) — uses __str__
print(repr(v1))        # Vector(3, 4) — uses __repr__
print(v1 == Vector(3, 4))  # True — uses __eq__
print(len(v1))         # 5 — uses __len__ (3-4-5 triangle)


# ---- 9. DATACLASSES (Python 3.7+) ----
# Like a shortcut for simple classes — reduces boilerplate
from dataclasses import dataclass

@dataclass
class Product:
    name: str
    price: float
    quantity: int = 0  # Default value

    def total_value(self):
        return self.price * self.quantity


# No need to write __init__, __repr__, __eq__ — auto-generated!
p1 = Product("Laptop", 999.99, 5)
p2 = Product("Laptop", 999.99, 5)

print(p1)            # Product(name='Laptop', price=999.99, quantity=5)
print(p1 == p2)      # True (auto-generated __eq__)
print(p1.total_value())  # 4999.95


# ---- 10. ABSTRACT CLASSES (like interfaces/abstract in TS) ----
from abc import ABC, abstractmethod

class Shape(ABC):  # Can't instantiate this directly
    @abstractmethod
    def area(self):
        pass  # Must be implemented by subclass

    @abstractmethod
    def perimeter(self):
        pass


class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)


class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return 3.14159 * self.radius ** 2

    def perimeter(self):
        return 2 * 3.14159 * self.radius


# shape = Shape()  # ERROR! Can't instantiate abstract class
rect = Rectangle(5, 3)
circle = Circle(7)

print(f"Rectangle — Area: {rect.area()}, Perimeter: {rect.perimeter()}")
print(f"Circle    — Area: {circle.area():.2f}, Perimeter: {circle.perimeter():.2f}")


# ---- 11. COMPOSITION (has-a vs is-a) ----
# Often preferred over inheritance — same as in JS
class Engine:
    def __init__(self, horsepower):
        self.horsepower = horsepower

    def start(self):
        return f"Engine ({self.horsepower}hp) started"


class Sedan:
    def __init__(self, brand, horsepower):
        self.brand = brand
        self.engine = Engine(horsepower)  # Has-an engine

    def start(self):
        return f"{self.brand}: {self.engine.start()}"


my_car = Sedan("Toyota", 200)
print(my_car.start())  # "Toyota: Engine (200hp) started"


print("\n✅ You've covered OOP & Classes! Next up: Modules & Imports")

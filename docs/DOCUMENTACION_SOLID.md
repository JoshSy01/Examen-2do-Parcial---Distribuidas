# Documentación de Principios SOLID — Inventory Manager

Este documento detalla dónde y cómo se aplican los cinco principios SOLID en el backend de **Inventory Manager**, qué problema resuelven y qué fragmentos de código mostrar durante la exposición.

---

## 1. S — Single Responsibility Principle (SRP)

> *"Una clase o módulo debe tener una única razón para cambiar."*

### Dónde se aplica
- [config.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/core/config.py): carga y valida variables de entorno.
- [product_repository.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/repositories/product_repository.py): únicamente ejecuta consultas y persistencia de `Product`.
- [product_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/product_service.py): únicamente orquesta reglas de negocio del CRUD de productos.
- [movement_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/movement_service.py): únicamente administra entradas/salidas y su transacción ACID.
- [products.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/api/routers/products.py): únicamente recibe peticiones HTTP, verifica RBAC y delega al servicio.

### Qué problema resuelve
Evita controladores "gordos" donde el SQL, las validaciones de negocio, la autenticación y las respuestas HTTP están mezcladas en un solo archivo difícil de mantener y probar.

---

## 2. O — Open/Closed Principle (OCP)

> *"Las entidades de software deben estar abiertas para su extensión, pero cerradas para su modificación."*

### Dónde se aplica
- [movement_strategies.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/movement_strategies.py)
- [movement_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/movement_service.py)

### Cómo funciona
`MovementOperationStrategy` define el contrato `apply(product_name, current_stock, quantity) -> int`. Cada tipo de movimiento (`EntryOperationStrategy`, `ExitOperationStrategy`) encapsula su propia regla. `MovementService` resuelve la estrategia mediante `get_movement_strategy()`.

### Qué problema resuelve
Si mañana se agrega un nuevo tipo de operación (por ejemplo `AJUSTE` o `DEVOLUCION`), basta con crear una nueva subclase de `MovementOperationStrategy` y registrarla en `MOVEMENT_STRATEGIES`, sin modificar `MovementService`.

---

## 3. L — Liskov Substitution Principle (LSP)

> *"Los objetos de una subclase deben poder reemplazar a los de su superclase sin alterar el correcto funcionamiento del programa."*

### Dónde se aplica
- [interfaces.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/repositories/interfaces.py)
- [product_repository.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/repositories/product_repository.py) (`SQLAlchemyProductRepository` e `InMemoryProductRepository`)
- [test_products.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/tests/test_products.py) (`test_liskov_substitution_with_in_memory_repository`)

### Cómo funciona
Tanto `SQLAlchemyProductRepository` (PostgreSQL) como `InMemoryProductRepository` (memoria) implementan `ProductReader` y `ProductWriter` respetando exactamente los tipos de retorno y contratos. `ProductService` funciona idénticamente con cualquiera de las dos implementaciones.

---

## 4. I — Interface Segregation Principle (ISP)

> *"Los clientes no deben verse forzados a depender de interfaces que no utilizan."*

### Dónde se aplica
- [interfaces.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/repositories/interfaces.py)
- [dashboard_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/dashboard_service.py)

### Cómo funciona
En lugar de una única interfaz `IRepository` con métodos de lectura, escritura, bloqueo y eliminación, se separaron `ProductReader`, `ProductWriter`, `MovementReader` y `MovementWriter`. `DashboardService` solo recibe `ProductReader` y `MovementReader`, por lo que nunca tiene acceso ni dependencia hacia `delete()` o `create()`.

---

## 5. D — Dependency Inversion Principle (DIP)

> *"Los módulos de alto nivel no deben depender de módulos de bajo nivel; ambos deben depender de abstracciones."*

### Dónde se aplica
- [product_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/product_service.py)
- [movement_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/movement_service.py)
- [dependencies.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/api/dependencies.py)

### Cómo funciona
Los servicios reciben en su `__init__` las abstracciones (`ProductReader`, `ProductWriter`, `MovementWriter`). FastAPI, a través de `dependencies.py`, inyecta las implementaciones concretas de SQLAlchemy en tiempo de ejecución.

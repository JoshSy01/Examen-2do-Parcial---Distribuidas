# Demostración de Propiedades ACID — Inventory Manager

Este documento explica cómo el sistema garantiza y permite demostrar en vivo las cuatro propiedades **ACID** sobre **PostgreSQL**.

---

## 1. Atomicidad (Atomicity)

> *"O se ejecutan todas las operaciones de la transacción, o no se ejecuta ninguna."*

### Implementación
En [movement_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/movement_service.py):
1. Se actualiza `product.stock` en la tabla `products`.
2. Se inserta el registro histórico en la tabla `movements`.
3. Solo al final se ejecuta `self.db.commit()`.
4. Ante cualquier excepción, el bloque `except` ejecuta `self.db.rollback()`.

### Cómo demostrarlo
1. Registra un producto con `stock = 10` (por ejemplo `id = 1`).
2. Envía un movimiento con `?simulate_error=true` (disponible en Swagger UI o `curl`):
   ```bash
   curl -X POST "http://localhost:8000/api/v1/movements?simulate_error=true" \
     -H "Authorization: Bearer <TOKEN>" \
     -H "Content-Type: application/json" \
     -d '{"product_id": 1, "movement_type": "SALIDA", "quantity": 5, "observation": "Prueba rollback"}'
   ```
3. La API responde `500 INTERNAL_SERVER_ERROR`.
4. Verifica en el listado de productos y en el historial: el stock sigue siendo `10` y **no** se guardó ningún movimiento parcial.

---

## 2. Consistencia (Consistency)

> *"Toda transacción lleva la base de datos de un estado válido a otro estado válido."*

### Implementación
Restricciones `CHECK`, `UNIQUE` y `FOREIGN KEY` directamente en PostgreSQL ([0001_initial_schema.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/migrations/versions/0001_initial_schema.py)):
- `ck_products_price_positive`: `price > 0`
- `ck_products_stock_non_negative`: `stock >= 0`
- `ck_movements_quantity_positive`: `quantity > 0`
- `ck_movements_valid_type`: `movement_type IN ('ENTRADA', 'SALIDA')`
- Clave única en `products.name` y clave foránea `movements.product_id -> products.id`.

### Cómo demostrarlo
- Intenta registrar una salida mayor al stock disponible desde la interfaz web o Swagger: el sistema rechaza la operación con `409 Conflict` (`INSUFFICIENT_STOCK`) y el stock nunca queda negativo.

---

## 3. Aislamiento (Isolation)

> *"Las transacciones concurrentes no interfieren entre sí ni generan estados corruptos."*

### Implementación
En [product_repository.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do Parcial/inventory-manager/backend/app/repositories/product_repository.py), `get_by_id_for_update()` utiliza:
```python
select(Product).where(Product.id == product_id).with_for_update()
```
Esto ejecuta `SELECT ... FOR UPDATE` en PostgreSQL, bloqueando la fila del producto hasta que la transacción actual realice `COMMIT` o `ROLLBACK`.

### Cómo demostrarlo
Ejecuta la prueba automatizada de concurrencia (`test_concurrent_exits_prevent_overselling`), donde 5 hilos solicitan simultáneamente retirar 4 unidades de un producto con `stock = 10`:
```bash
docker compose exec backend pytest tests/test_movements_acid.py -v
```
Resultado comprobable: exactamente 2 hilos tienen éxito (`stock` final = `2`) y 3 reciben `InsufficientStockException`.

---

## 4. Durabilidad (Durability)

> *"Una vez confirmada la transacción, los datos persisten aunque el sistema se reinicie."*

### Implementación
En [docker-compose.yml](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/docker-compose.yml), PostgreSQL utiliza el volumen persistente `postgres_data:/var/lib/postgresql/data`.

### Cómo demostrarlo
1. Registra un producto y una entrada en la interfaz web.
2. Detén y vuelve a levantar los contenedores:
   ```bash
   docker compose down
   docker compose up -d
   ```
3. Recarga la aplicación web: todos los productos y movimientos siguen intactos en PostgreSQL.

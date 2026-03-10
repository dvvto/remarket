-- Drop trigger
DROP TRIGGER IF EXISTS update_products_updated_at ON products;

-- Drop function
DROP FUNCTION IF EXISTS update_updated_at_column();

-- Drop index
DROP INDEX IF EXISTS idx_products_status;

-- Drop table
DROP TABLE IF EXISTS products;

-- Drop enum type
DROP TYPE IF EXISTS product_status;
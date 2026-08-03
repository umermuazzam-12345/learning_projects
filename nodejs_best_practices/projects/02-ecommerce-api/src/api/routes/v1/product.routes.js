const express = require('express');
const router = express.Router();
const productController = require('../../controllers/product.controller');
const { auth, authorize } = require('../../middlewares/auth.middleware');
const validate = require('../../middlewares/validate.middleware');
const {
  createProductSchema,
  updateProductSchema,
  productIdSchema,
  listProductsSchema,
} = require('../../validators/product.validator');

// Public routes
router.get('/', validate(listProductsSchema, 'query'), productController.getProducts);
router.get('/:id', validate(productIdSchema, 'params'), productController.getProductById);

// Admin-only routes
router.post(
  '/',
  auth,
  authorize('admin'),
  validate(createProductSchema),
  productController.createProduct
);

router.put(
  '/:id',
  auth,
  authorize('admin'),
  validate(productIdSchema, 'params'),
  validate(updateProductSchema),
  productController.updateProduct
);

router.delete(
  '/:id',
  auth,
  authorize('admin'),
  validate(productIdSchema, 'params'),
  productController.deleteProduct
);

module.exports = router;

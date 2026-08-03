const express = require('express');
const router = express.Router();
const orderController = require('../../controllers/order.controller');
const { auth, authorize } = require('../../middlewares/auth.middleware');
const validate = require('../../middlewares/validate.middleware');
const {
  createOrderSchema,
  orderIdSchema,
  updateStatusSchema,
  listOrdersSchema,
} = require('../../validators/order.validator');

// All order routes require authentication
router.use(auth);

router.post('/', validate(createOrderSchema), orderController.createOrder);
router.get('/', validate(listOrdersSchema, 'query'), orderController.getUserOrders);
router.get('/:id', validate(orderIdSchema, 'params'), orderController.getOrderById);

// Admin-only: update order status
router.patch(
  '/:id/status',
  authorize('admin'),
  validate(orderIdSchema, 'params'),
  validate(updateStatusSchema),
  orderController.updateOrderStatus
);

module.exports = router;

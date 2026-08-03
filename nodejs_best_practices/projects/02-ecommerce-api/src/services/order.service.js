const mongoose = require('mongoose');
const Order = require('../models/order.model');
const Product = require('../models/product.model');
const ApiError = require('../utils/ApiError');
const logger = require('../utils/logger');

const createOrder = async (userId, orderData) => {
  const session = await mongoose.startSession();
  session.startTransaction();

  try {
    const { items, shippingAddress } = orderData;
    const orderItems = [];
    let totalAmount = 0;

    // Validate stock and build order items
    for (const item of items) {
      const product = await Product.findById(item.product).session(session);

      if (!product) {
        throw new ApiError(404, `Product not found: ${item.product}`);
      }

      if (!product.isActive) {
        throw new ApiError(400, `Product is not available: ${product.name}`);
      }

      if (product.stock < item.quantity) {
        throw new ApiError(400, `Insufficient stock for ${product.name}. Available: ${product.stock}`);
      }

      // Decrease stock
      product.stock -= item.quantity;
      await product.save({ session });

      // Snapshot the product details at time of purchase
      orderItems.push({
        product: product._id,
        name: product.name,
        quantity: item.quantity,
        price: product.price,
      });

      totalAmount += product.price * item.quantity;
    }

    // Create the order
    const [order] = await Order.create(
      [
        {
          user: userId,
          items: orderItems,
          totalAmount,
          shippingAddress,
        },
      ],
      { session }
    );

    await session.commitTransaction();

    logger.info('Order created', { orderId: order._id, userId, totalAmount });

    return order;
  } catch (error) {
    await session.abortTransaction();
    throw error;
  } finally {
    session.endSession();
  }
};

const getUserOrders = async (userId, query) => {
  const { page = 1, limit = 10, status } = query;

  const filter = { user: userId };
  if (status) filter.status = status;

  const result = await Order.paginate(filter, {
    page: parseInt(page),
    limit: Math.min(parseInt(limit), 50),
    sort: '-createdAt',
    populate: 'items.product',
  });

  return result;
};

const getOrderById = async (orderId, userId) => {
  const order = await Order.findById(orderId).populate('items.product', 'name images');

  if (!order) {
    throw new ApiError(404, 'Order not found');
  }

  // Regular users can only see their own orders
  if (order.user.toString() !== userId.toString()) {
    throw new ApiError(403, 'Not authorized to view this order');
  }

  return order;
};

const updateOrderStatus = async (orderId, status) => {
  const order = await Order.findById(orderId);

  if (!order) {
    throw new ApiError(404, 'Order not found');
  }

  // Validate status transitions
  const validTransitions = {
    pending: ['processing', 'cancelled'],
    processing: ['shipped', 'cancelled'],
    shipped: ['delivered'],
    delivered: [],
    cancelled: [],
  };

  if (!validTransitions[order.status].includes(status)) {
    throw new ApiError(
      400,
      `Cannot transition from "${order.status}" to "${status}"`
    );
  }

  order.status = status;
  await order.save();

  logger.info('Order status updated', { orderId, status });

  return order;
};

module.exports = { createOrder, getUserOrders, getOrderById, updateOrderStatus };

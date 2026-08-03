const orderService = require('../../services/order.service');
const asyncHandler = require('../../utils/asyncHandler');
const ApiResponse = require('../../utils/ApiResponse');

const createOrder = asyncHandler(async (req, res) => {
  const order = await orderService.createOrder(req.user._id, req.body);
  res.status(201).json(new ApiResponse(201, order, 'Order placed successfully'));
});

const getUserOrders = asyncHandler(async (req, res) => {
  const result = await orderService.getUserOrders(req.user._id, req.query);
  res.status(200).json(new ApiResponse(200, result, 'Orders fetched'));
});

const getOrderById = asyncHandler(async (req, res) => {
  const order = await orderService.getOrderById(req.params.id, req.user._id);
  res.status(200).json(new ApiResponse(200, order, 'Order fetched'));
});

const updateOrderStatus = asyncHandler(async (req, res) => {
  const order = await orderService.updateOrderStatus(req.params.id, req.body.status);
  res.status(200).json(new ApiResponse(200, order, 'Order status updated'));
});

module.exports = { createOrder, getUserOrders, getOrderById, updateOrderStatus };

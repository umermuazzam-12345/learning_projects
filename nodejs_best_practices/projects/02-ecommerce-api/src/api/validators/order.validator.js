const Joi = require('joi');
const { ORDER_STATUS } = require('../../config/constants');

const objectId = Joi.string().pattern(/^[0-9a-fA-F]{24}$/);

const createOrderSchema = Joi.object({
  items: Joi.array()
    .items(
      Joi.object({
        product: objectId.required(),
        quantity: Joi.number().integer().min(1).required(),
      })
    )
    .min(1)
    .required()
    .messages({ 'array.min': 'Order must have at least one item' }),
  shippingAddress: Joi.object({
    street: Joi.string().trim().required(),
    city: Joi.string().trim().required(),
    state: Joi.string().trim().required(),
    zipCode: Joi.string().trim().required(),
    country: Joi.string().trim().required(),
  }).required(),
});

const orderIdSchema = Joi.object({
  id: objectId.required().messages({ 'string.pattern.base': 'Invalid order ID' }),
});

const updateStatusSchema = Joi.object({
  status: Joi.string()
    .valid(...Object.values(ORDER_STATUS))
    .required(),
});

const listOrdersSchema = Joi.object({
  page: Joi.number().integer().min(1).default(1),
  limit: Joi.number().integer().min(1).max(50).default(10),
  status: Joi.string().valid(...Object.values(ORDER_STATUS)),
});

module.exports = {
  createOrderSchema,
  orderIdSchema,
  updateStatusSchema,
  listOrdersSchema,
};

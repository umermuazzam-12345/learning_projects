const Joi = require('joi');
const { PRODUCT_CATEGORIES } = require('../../config/constants');

const objectId = Joi.string().pattern(/^[0-9a-fA-F]{24}$/);

const createProductSchema = Joi.object({
  name: Joi.string().trim().min(2).max(100).required(),
  description: Joi.string().trim().max(2000).required(),
  price: Joi.number().min(0).precision(2).required(),
  category: Joi.string()
    .valid(...PRODUCT_CATEGORIES)
    .required(),
  stock: Joi.number().integer().min(0).default(0),
  images: Joi.array()
    .items(
      Joi.object({
        url: Joi.string().uri().required(),
        alt: Joi.string().max(200).default(''),
      })
    )
    .max(10)
    .default([]),
});

const updateProductSchema = Joi.object({
  name: Joi.string().trim().min(2).max(100),
  description: Joi.string().trim().max(2000),
  price: Joi.number().min(0).precision(2),
  category: Joi.string().valid(...PRODUCT_CATEGORIES),
  stock: Joi.number().integer().min(0),
  images: Joi.array()
    .items(
      Joi.object({
        url: Joi.string().uri().required(),
        alt: Joi.string().max(200).default(''),
      })
    )
    .max(10),
  isActive: Joi.boolean(),
}).min(1);

const productIdSchema = Joi.object({
  id: objectId.required().messages({ 'string.pattern.base': 'Invalid product ID' }),
});

const listProductsSchema = Joi.object({
  page: Joi.number().integer().min(1).default(1),
  limit: Joi.number().integer().min(1).max(100).default(10),
  sort: Joi.string().max(50).default('-createdAt'),
  category: Joi.string().valid(...PRODUCT_CATEGORIES),
  minPrice: Joi.number().min(0),
  maxPrice: Joi.number().min(0),
  search: Joi.string().trim().max(100),
});

module.exports = {
  createProductSchema,
  updateProductSchema,
  productIdSchema,
  listProductsSchema,
};

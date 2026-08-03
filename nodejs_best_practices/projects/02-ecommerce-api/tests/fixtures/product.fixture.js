const mongoose = require('mongoose');
const Product = require('../../src/models/product.model');
const { admin } = require('./user.fixture');

const productOne = {
  _id: new mongoose.Types.ObjectId(),
  name: 'Wireless Headphones',
  description: 'High quality wireless headphones with noise cancellation',
  price: 79.99,
  category: 'electronics',
  stock: 50,
  images: [{ url: 'https://example.com/headphones.jpg', alt: 'Headphones' }],
  isActive: true,
  createdBy: admin._id,
};

const productTwo = {
  _id: new mongoose.Types.ObjectId(),
  name: 'Running Shoes',
  description: 'Lightweight running shoes for daily training',
  price: 129.99,
  category: 'sports',
  stock: 30,
  images: [{ url: 'https://example.com/shoes.jpg', alt: 'Running shoes' }],
  isActive: true,
  createdBy: admin._id,
};

const productOutOfStock = {
  _id: new mongoose.Types.ObjectId(),
  name: 'Limited Edition Watch',
  description: 'Sold out limited edition watch',
  price: 999.99,
  category: 'electronics',
  stock: 0,
  isActive: true,
  createdBy: admin._id,
};

const insertProducts = async () => {
  await Product.create([productOne, productTwo, productOutOfStock]);
};

module.exports = {
  productOne,
  productTwo,
  productOutOfStock,
  insertProducts,
};

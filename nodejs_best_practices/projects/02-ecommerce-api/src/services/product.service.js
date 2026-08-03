const Product = require('../models/product.model');
const ApiError = require('../utils/ApiError');

const createProduct = async (userId, productData) => {
  const product = await Product.create({
    ...productData,
    createdBy: userId,
  });
  return product;
};

const getProducts = async (query) => {
  const {
    page = 1,
    limit = 10,
    sort = '-createdAt',
    category,
    minPrice,
    maxPrice,
    search,
  } = query;

  // Build filter
  const filter = { isActive: true };

  if (category) {
    filter.category = category;
  }

  if (minPrice || maxPrice) {
    filter.price = {};
    if (minPrice) filter.price.$gte = parseFloat(minPrice);
    if (maxPrice) filter.price.$lte = parseFloat(maxPrice);
  }

  if (search) {
    filter.$or = [
      { name: { $regex: search, $options: 'i' } },
      { description: { $regex: search, $options: 'i' } },
    ];
  }

  // Build sort string
  const sortBy = typeof sort === 'string' ? sort.split(',').join(' ') : '-createdAt';

  const result = await Product.paginate(filter, {
    page: parseInt(page),
    limit: Math.min(parseInt(limit), 100),
    sort: sortBy,
    select: '-__v',
  });

  return result;
};

const getProductById = async (productId) => {
  const product = await Product.findById(productId).populate('createdBy', 'name');

  if (!product) {
    throw new ApiError(404, 'Product not found');
  }

  return product;
};

const updateProduct = async (productId, updateData) => {
  const product = await Product.findByIdAndUpdate(productId, updateData, {
    new: true,
    runValidators: true,
  });

  if (!product) {
    throw new ApiError(404, 'Product not found');
  }

  return product;
};

const deleteProduct = async (productId) => {
  const product = await Product.findByIdAndDelete(productId);

  if (!product) {
    throw new ApiError(404, 'Product not found');
  }

  return product;
};

module.exports = {
  createProduct,
  getProducts,
  getProductById,
  updateProduct,
  deleteProduct,
};

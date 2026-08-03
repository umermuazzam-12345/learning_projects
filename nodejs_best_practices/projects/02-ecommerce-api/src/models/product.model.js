const mongoose = require('mongoose');
const { PRODUCT_CATEGORIES } = require('../config/constants');
const paginate = require('./plugins/paginate.plugin');

const productSchema = new mongoose.Schema(
  {
    name: {
      type: String,
      required: [true, 'Product name is required'],
      trim: true,
      maxlength: [100, 'Name cannot exceed 100 characters'],
    },
    description: {
      type: String,
      required: [true, 'Description is required'],
      maxlength: 2000,
    },
    price: {
      type: Number,
      required: [true, 'Price is required'],
      min: [0, 'Price cannot be negative'],
    },
    category: {
      type: String,
      required: true,
      enum: {
        values: PRODUCT_CATEGORIES,
        message: '{VALUE} is not a valid category',
      },
    },
    stock: {
      type: Number,
      required: true,
      min: 0,
      default: 0,
    },
    images: [
      {
        url: { type: String, required: true },
        alt: { type: String, default: '' },
      },
    ],
    isActive: {
      type: Boolean,
      default: true,
    },
    createdBy: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User',
      required: true,
    },
  },
  {
    timestamps: true,
    toJSON: { virtuals: true },
    toObject: { virtuals: true },
  }
);

// Indexes for common queries
productSchema.index({ category: 1, price: -1 });
productSchema.index({ isActive: 1, createdAt: -1 });

// Virtual: thumbnail
productSchema.virtual('thumbnail').get(function () {
  return this.images && this.images.length > 0 ? this.images[0].url : null;
});

productSchema.plugin(paginate);

module.exports = mongoose.model('Product', productSchema);

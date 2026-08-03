import 'dart:convert';
import 'package:http/http.dart' as http;

import '../models/comment.dart';
import '../models/post.dart';

class ApiService {
  static const String _baseUrl = 'https://jsonplaceholder.typicode.com';

  final http.Client _client;

  ApiService({http.Client? client}) : _client = client ?? http.Client();

  Future<List<Post>> fetchPosts() async {
    final res = await _client.get(Uri.parse('$_baseUrl/posts'));
    if (res.statusCode != 200) {
      throw ApiException('Failed to load posts (${res.statusCode})');
    }
    final List<dynamic> data = jsonDecode(res.body) as List<dynamic>;
    return data
        .map((j) => Post.fromJson(j as Map<String, dynamic>))
        .toList();
  }

  Future<List<Comment>> fetchComments(int postId) async {
    final res = await _client.get(
      Uri.parse('$_baseUrl/posts/$postId/comments'),
    );
    if (res.statusCode != 200) {
      throw ApiException('Failed to load comments (${res.statusCode})');
    }
    final List<dynamic> data = jsonDecode(res.body) as List<dynamic>;
    return data
        .map((j) => Comment.fromJson(j as Map<String, dynamic>))
        .toList();
  }

  void dispose() => _client.close();
}

class ApiException implements Exception {
  final String message;
  ApiException(this.message);
  @override
  String toString() => message;
}

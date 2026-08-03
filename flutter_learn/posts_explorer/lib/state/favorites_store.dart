import 'package:flutter/foundation.dart';

/// In-memory favorites. Survives navigation, wiped on app restart.
/// Swap for `shared_preferences` later to persist across launches.
class FavoritesStore extends ChangeNotifier {
  final Set<int> _ids = <int>{};

  Set<int> get ids => Set.unmodifiable(_ids);
  int get count => _ids.length;

  bool contains(int postId) => _ids.contains(postId);

  void toggle(int postId) {
    if (!_ids.add(postId)) _ids.remove(postId);
    notifyListeners();
  }

  void clear() {
    if (_ids.isEmpty) return;
    _ids.clear();
    notifyListeners();
  }
}

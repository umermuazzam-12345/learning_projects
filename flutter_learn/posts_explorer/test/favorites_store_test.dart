import 'package:flutter_test/flutter_test.dart';
import 'package:posts_explorer/state/favorites_store.dart';

void main() {
  group('FavoritesStore', () {
    test('toggle adds and removes ids', () {
      final store = FavoritesStore();
      expect(store.contains(1), isFalse);

      store.toggle(1);
      expect(store.contains(1), isTrue);
      expect(store.count, 1);

      store.toggle(1);
      expect(store.contains(1), isFalse);
      expect(store.count, 0);
    });

    test('notifies listeners on toggle', () {
      final store = FavoritesStore();
      var notifications = 0;
      store.addListener(() => notifications++);

      store.toggle(1);
      store.toggle(2);
      store.toggle(1);

      expect(notifications, 3);
    });

    test('clear empties the set and notifies once', () {
      final store = FavoritesStore()
        ..toggle(1)
        ..toggle(2);
      var notifications = 0;
      store.addListener(() => notifications++);

      store.clear();
      expect(store.count, 0);
      expect(notifications, 1);

      store.clear();
      expect(notifications, 1, reason: 'clear on empty should not notify');
    });
  });
}

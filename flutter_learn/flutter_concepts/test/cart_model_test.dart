// Unit test — tests a plain Dart class with NO widgets involved. These are
// fast and don't need a rendered UI. Run all tests with:
//   C:\Users\PERA\flutter\bin\flutter.bat test
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_concepts/demos/state/change_notifier_demo.dart';

void main() {
  group('CartModel', () {
    test('starts empty', () {
      final cart = CartModel();
      expect(cart.itemCount, 0);
      expect(cart.total, 0);
    });

    test('add() increases count and total', () {
      final cart = CartModel();
      cart.add(2.50);
      cart.add(9.99);
      expect(cart.itemCount, 2);
      expect(cart.total, closeTo(12.49, 0.0001));
    });

    test('clear() empties the cart', () {
      final cart = CartModel()
        ..add(1.00)
        ..add(2.00);
      cart.clear();
      expect(cart.itemCount, 0);
      expect(cart.total, 0);
    });

    test('notifies listeners on change', () {
      final cart = CartModel();
      var notifications = 0;
      cart.addListener(() => notifications++);
      cart.add(5.0); // 1 notification
      cart.clear(); // 1 notification
      cart.clear(); // no-op when already empty → no notification
      expect(notifications, 2);
    });
  });
}

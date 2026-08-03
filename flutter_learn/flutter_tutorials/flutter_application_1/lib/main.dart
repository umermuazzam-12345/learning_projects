import 'package:flutter/material.dart';

void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return const MaterialApp(title: 'Hello', home: TodoToggle());
  }
}

class TodoToggle extends StatefulWidget {
  const TodoToggle({super.key});
  @override
  State<TodoToggle> createState() => _TodoToggleState();
}

class _TodoToggleState extends State<TodoToggle> {
  bool done = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Checkbox(
              value: done,
              onChanged: (v) => setState(() => done = v ?? false),
            ),
            Text(done ? 'Done' : 'Todo'),
          ],
        ),
      ),
    );
    ;
  }
}

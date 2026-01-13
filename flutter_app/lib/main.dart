import 'package:flutter/material.dart';
import 'pages/dashboard_page.dart';

void main() {
  runApp(const GoldAiApp());
}

class GoldAiApp extends StatelessWidget {
  const GoldAiApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Gold AI Trade',
      theme: ThemeData.dark(useMaterial3: true),
      home: const DashboardPage(),
    );
  }
}

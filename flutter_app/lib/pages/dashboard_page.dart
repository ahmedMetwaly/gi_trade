import 'package:flutter/material.dart';

class DashboardPage extends StatelessWidget {
  const DashboardPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Dashboard')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: const [
          _InfoCard(title: 'Trend', value: 'Bullish (72%)'),
          _InfoCard(title: 'Quote', value: 'XAUUSD 2345.10 / 2345.35'),
          _InfoCard(title: 'Signals', value: 'Latest signal: BUY'),
          _InfoCard(title: 'Bot', value: 'Status: Disabled'),
        ],
      ),
    );
  }
}

class _InfoCard extends StatelessWidget {
  const _InfoCard({required this.title, required this.value});

  final String title;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        title: Text(title),
        subtitle: Text(value),
      ),
    );
  }
}

import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import 'barcode_scanner_page.dart';
import 'product_detail_page.dart';

class ConnectedPage extends StatefulWidget {
  final String serverIp;

  const ConnectedPage({super.key, required this.serverIp});

  @override
  State<ConnectedPage> createState() => _ConnectedPageState();
}

class _ConnectedPageState extends State<ConnectedPage> {
  List<Map<String, dynamic>> _products = [];
  final List<Map<String, dynamic>> _pickedItems = [];
  List<Map<String, dynamic>> _remoteItems = [];
  bool _showUnrecorded = false;
  bool _isLoading = true;
  String? _errorMessage;
  Timer? _pollingTimer;

  @override
  void initState() {
    super.initState();
    _fetchProducts();
    _fetchInventoryItems();
    _startInventoryPolling();
  }

  @override
  void dispose() {
    _pollingTimer?.cancel();
    super.dispose();
  }

  void _startInventoryPolling() {
    _pollingTimer = Timer.periodic(const Duration(seconds: 5), (_) {
      _fetchInventoryItems();
    });
  }

  Future<void> _fetchProducts() async {
    final uri = Uri.parse('http://${widget.serverIp}:8000/api/destilaty/');

    try {
      final response = await http.get(uri);
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data is List) {
          setState(() {
            _products = data
                .whereType<Map<String, dynamic>>()
                .toList();
            _isLoading = false;
          });
        } else {
          setState(() {
            _errorMessage = 'Očekávaný seznam, server vrátil jiné data.';
            _isLoading = false;
          });
        }
      } else {
        setState(() {
          _errorMessage = 'Chyba serveru: ${response.statusCode}';
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _errorMessage = 'Nelze načíst data: $e';
        _isLoading = false;
      });
    }
  }

  Future<void> _fetchInventoryItems() async {
    final uri = Uri.parse('http://${widget.serverIp}:8000/api/inventory/items/');

    try {
      final response = await http.get(uri);
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data is Map<String, dynamic>) {
          final items = data['items'];
          if (items is List) {
            setState(() {
              _remoteItems = items
                  .whereType<Map<String, dynamic>>()
                  .toList();
              _errorMessage = null;
              _isLoading = false;
            });
            return;
          }
        }
        setState(() {
          _errorMessage = 'Očekávaný seznam položek, server vrátil jiné data.';
          _isLoading = false;
        });
      } else {
        setState(() {
          _errorMessage = 'Chyba serveru inventury: ${response.statusCode}';
          _isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        _errorMessage = 'Nelze načíst inventuru: $e';
        _isLoading = false;
      });
    }
  }

  Future<bool> _saveInventoryItemToServer(Map<String, dynamic> item) async {
    final uri = item['id'] != null
        ? Uri.parse('http://${widget.serverIp}:8000/api/inventory/items/${item['id']}/update/')
        : Uri.parse('http://${widget.serverIp}:8000/api/inventory/items/add/');

    final volumeText = item['quantity']?.toString() ?? item['volume']?.toString() ?? '';
    final volume = int.tryParse(volumeText);
    if (volume == null) {
      return false;
    }

    final payload = <String, dynamic>{'volume': volume};
    if (item['id'] == null) {
      payload['ean'] = item['ean']?.toString() ?? '';
    }

    try {
      final response = await http.post(
        uri,
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(payload),
      );
      if (response.statusCode == 200) {
        await _fetchInventoryItems();
        return true;
      }
    } catch (_) {
      // ignore
    }
    return false;
  }

  List<String> get _productNames {
    final names = _products
        .map((product) => product['name']?.toString() ?? product['destilat_name']?.toString() ?? '')
        .where((name) => name.isNotEmpty)
        .toSet()
        .toList();
    names.sort((a, b) => a.toLowerCase().compareTo(b.toLowerCase()));
    return names;
  }

  List<Map<String, dynamic>> get _unrecordedItems {
    final recordedEans = {
      ..._pickedItems.map((item) => item['ean']?.toString().trim()).whereType<String>(),
      ..._remoteItems.map((item) => item['ean']?.toString().trim()).whereType<String>(),
    };
    return _products.where((product) {
      final ean = product['ean']?.toString().trim();
      return ean != null && !recordedEans.contains(ean);
    }).toList();
  }

  Future<bool> _confirmDuplicateEntry(Map<String, dynamic> product) async {
    final ean = product['ean']?.toString();
    if (ean == null) return true;
    final alreadyExists = _pickedItems.any((item) => item['ean']?.toString() == ean) ||
        _remoteItems.any((item) => item['ean']?.toString() == ean);
    if (!alreadyExists) return true;

    final confirm = await showDialog<bool>(
      context: context,
      builder: (context) {
        return AlertDialog(
          title: const Text('Položka již evidována'),
          content: const Text('Tento produkt je již v seznamu. Chcete ho evidovat znovu?'),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(false),
              child: const Text('Zrušit'),
            ),
            FilledButton(
              onPressed: () => Navigator.of(context).pop(true),
              child: const Text('Evidovat znovu'),
            ),
          ],
        );
      },
    );

    return confirm == true;
  }

  void _onProductSelected(String selection) async {
    final matched = _products.firstWhere(
      (product) {
        final name = product['name']?.toString() ?? product['destilat_name']?.toString() ?? '';
        return name.toLowerCase() == selection.toLowerCase();
      },
      orElse: () => {},
    );

    if (matched.isNotEmpty) {
      final shouldContinue = await _confirmDuplicateEntry(matched);
      if (!mounted) return;
      if (!shouldContinue) return;

      final pickedItem = await Navigator.of(context).push<Map<String, dynamic>>(
        MaterialPageRoute(
          builder: (pageContext) => ProductDetailPage(product: matched, serverIp: widget.serverIp),
        ),
      );
      if (!mounted) return;
      if (pickedItem != null) {
        setState(() {
          _pickedItems.add(pickedItem);
        });

        final saved = await _saveInventoryItemToServer(pickedItem);
        if (!mounted) return;
        final messenger = ScaffoldMessenger.of(context);
        if (saved) {
          messenger.showSnackBar(
            const SnackBar(content: Text('Položka byla uložena na server a seznam se aktualizuje.')),
          );
        } else {
          messenger.showSnackBar(
            const SnackBar(content: Text('Nepodařilo se uložit položku na server.')),
          );
        }
      }
    }
  }

  Widget _buildPickedItemsList() {
    final recordedItems = [
      ..._pickedItems,
      ..._remoteItems.where((remote) {
        final remoteEan = remote['ean']?.toString();
        return remoteEan != null && !_pickedItems.any((item) => item['ean']?.toString() == remoteEan);
      }),
    ];
    final unrecordedItems = _showUnrecorded ? _unrecordedItems : [];
    final hasRecorded = recordedItems.isNotEmpty;
    final hasUnrecorded = unrecordedItems.isNotEmpty;

    if (!hasRecorded && !hasUnrecorded) {
      return const Center(
        child: Text('Seznam položek je zatím prázdný.'),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Uložené položky:', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        const SizedBox(height: 12),
        Container(
          color: Colors.grey.shade200,
          padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 12),
          child: Row(
            children: const [
              Expanded(flex: 4, child: Text('Název', style: TextStyle(fontWeight: FontWeight.bold))),
              Expanded(flex: 2, child: Text('Objem', style: TextStyle(fontWeight: FontWeight.bold))),
              Expanded(flex: 2, child: Text('Množství', style: TextStyle(fontWeight: FontWeight.bold))),
            ],
          ),
        ),
        const SizedBox(height: 8),
        if (!hasRecorded)
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 8),
            child: Text('Žádné uložené položky.'),
          )
        else
          Expanded(
            child: ListView.separated(
              itemCount: recordedItems.length,
              separatorBuilder: (context, index) => const Divider(height: 0),
              itemBuilder: (context, index) {
                final item = recordedItems[index];
                final name = item['name']?.toString() ?? item['destilat_name']?.toString() ?? '';
                final volume = item['max_volume']?.toString() ?? '';
                final quantity = item['quantity']?.toString() ?? item['volume']?.toString() ?? '';
                final isLocalItem = _pickedItems.any((local) => local['ean']?.toString() == item['ean']?.toString());

                final row = InkWell(
                  onTap: () async {
                    final productForEdit = <String, dynamic>{
                      if (item['id'] != null) 'id': item['id'],
                      'ean': item['ean'],
                      'name': item['name'] ?? item['destilat_name'],
                      'max_volume': item['max_volume'],
                      'quantity': quantity,
                      'image': item['image'] ?? item['destilat_image'],
                    };
                    final navigator = Navigator.of(context);
                    final messenger = ScaffoldMessenger.of(context);
                    final updatedItem = await navigator.push<Map<String, dynamic>>(
                      MaterialPageRoute(
                        builder: (_) => ProductDetailPage(
                          product: productForEdit,
                          serverIp: widget.serverIp,
                          initialQuantity: quantity,
                        ),
                      ),
                    );
                    if (!mounted || updatedItem == null) return;
                    setState(() {
                      final existingIndex = _pickedItems.indexWhere((local) => local['ean']?.toString() == item['ean']?.toString());
                      if (existingIndex >= 0) {
                        _pickedItems[existingIndex] = updatedItem;
                      } else if (item['id'] != null) {
                        _pickedItems.add(updatedItem);
                      }
                    });
                    final saved = await _saveInventoryItemToServer(updatedItem);
                    if (!mounted) return;
                    if (saved) {
                      messenger.showSnackBar(
                        const SnackBar(content: Text('Položka byla upravena a uložena.')),
                      );
                    } else {
                      messenger.showSnackBar(
                        const SnackBar(content: Text('Nepodařilo se upravit položku na serveru.')),
                      );
                    }
                  },
                  child: Container(
                    padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 12),
                    child: Row(
                      children: [
                        Expanded(flex: 4, child: Text(name)),
                        Expanded(flex: 2, child: Text(volume.isNotEmpty ? '$volume l' : '')),
                        Expanded(flex: 2, child: Text(quantity)),
                      ],
                    ),
                  ),
                );

                if (isLocalItem) {
                  return Dismissible(
                    key: ValueKey(item['ean'] ?? index),
                    direction: DismissDirection.endToStart,
                    background: Container(
                      color: Colors.redAccent,
                      alignment: Alignment.centerRight,
                      padding: const EdgeInsets.symmetric(horizontal: 20),
                      child: const Icon(Icons.delete, color: Colors.white),
                    ),
                    onDismissed: (_) {
                      setState(() {
                        _pickedItems.removeWhere((local) => local['ean']?.toString() == item['ean']?.toString());
                      });
                    },
                    child: row,
                  );
                }

                return row;
              },
            ),
          ),
        if (_showUnrecorded) ...[
          const SizedBox(height: 20),
          const Text('Neevidované položky:', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
          const SizedBox(height: 12),
          if (!hasUnrecorded)
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 8),
              child: Text('Žádné neevidované položky.'),
            )
          else
            Expanded(
              child: ListView.separated(
                itemCount: unrecordedItems.length,
                separatorBuilder: (context, index) => const Divider(height: 0),
                itemBuilder: (context, index) {
                  final item = unrecordedItems[index];
                  final name = item['name']?.toString() ?? item['destilat_name']?.toString() ?? '';
                  final volume = item['max_volume']?.toString() ?? '';
                  return Container(
                    color: Colors.grey.shade100,
                    padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 12),
                    child: Row(
                      children: [
                        Expanded(flex: 4, child: Text(name, style: TextStyle(color: Colors.grey.shade700))),
                        Expanded(flex: 2, child: Text(volume.isNotEmpty ? '$volume l' : '', style: TextStyle(color: Colors.grey.shade700))),
                        const Expanded(flex: 2, child: Text('')),
                      ],
                    ),
                  );
                },
              ),
            ),
        ],
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Výběr destilátu'),
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20.0),
          child: _isLoading
              ? const Center(child: CircularProgressIndicator())
              : _errorMessage != null
                  ? Center(child: Text(_errorMessage!))
                  : Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Vyberte destilát:',
                          style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                        ),
                        const SizedBox(height: 12),
                        Row(
                          children: [
                            Expanded(
                              child: Autocomplete<String>(
                                optionsBuilder: (TextEditingValue textEditingValue) {
                                  if (textEditingValue.text.isEmpty) {
                                    return const Iterable<String>.empty();
                                  }
                                  return _productNames.where((option) {
                                    return option.toLowerCase().contains(textEditingValue.text.toLowerCase());
                                  });
                                },
                                onSelected: _onProductSelected,
                                fieldViewBuilder: (context, controller, focusNode, onFieldSubmitted) {
                                  return TextField(
                                    controller: controller,
                                    focusNode: focusNode,
                                    decoration: const InputDecoration(
                                      labelText: 'Hledat destilát',
                                      border: OutlineInputBorder(),
                                    ),
                                    onSubmitted: (value) => onFieldSubmitted(),
                                  );
                                },
                              ),
                            ),
                            const SizedBox(width: 12),
                            SizedBox(
                              height: 56,
                              width: 56,
                              child: FilledButton(
                                style: FilledButton.styleFrom(
                                  padding: EdgeInsets.zero,
                                  shape: RoundedRectangleBorder(
                                    borderRadius: BorderRadius.circular(12),
                                  ),
                                ),
                                onPressed: () async {
                                  final result = await Navigator.of(context).push<Map<String, dynamic>>(
                                    MaterialPageRoute(
                                      builder: (pageContext) => BarcodeScannerPage(products: _products),
                                    ),
                                  );
                                  if (!mounted) return;
                                  if (result != null) {
                                    final shouldContinue = await _confirmDuplicateEntry(result);
                                    if (!mounted) return;
                                    if (!shouldContinue) return;
                                    // ignore: use_build_context_synchronously
                                    final navigator = Navigator.of(context);
                                    final pickedItem = await navigator.push<Map<String, dynamic>>(
                                      MaterialPageRoute(
                                        builder: (pageContext) => ProductDetailPage(product: result, serverIp: widget.serverIp),
                                      ),
                                    );
                                    if (!mounted) return;
                                    if (pickedItem != null) {
                                      setState(() {
                                        _pickedItems.add(pickedItem);
                                      });
                                      final saved = await _saveInventoryItemToServer(pickedItem);
                                      if (!mounted) return;
                                      // ignore: use_build_context_synchronously
                                      final messenger = ScaffoldMessenger.of(context);
                                      if (saved) {
                                        messenger.showSnackBar(
                                          const SnackBar(content: Text('Položka byla uložena na server a seznam se aktualizuje.')),
                                        );
                                      } else {
                                        messenger.showSnackBar(
                                          const SnackBar(content: Text('Nepodařilo se uložit položku na server.')),
                                        );
                                      }
                                    }
                                  }
                                },
                                child: const Icon(Icons.camera_alt_outlined, size: 28),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 20),
                        CheckboxListTile(
                          contentPadding: EdgeInsets.zero,
                          title: const Text('Zobrazit neevidované položky'),
                          value: _showUnrecorded,
                          onChanged: (value) {
                            if (value == null) return;
                            setState(() {
                              _showUnrecorded = value;
                            });
                          },
                          controlAffinity: ListTileControlAffinity.leading,
                        ),
                        const SizedBox(height: 12),
                        const Text(
                          'Naskenujte nebo vyberte destilát pro detail.',
                          style: TextStyle(fontSize: 16),
                        ),
                        const SizedBox(height: 20),
                        Expanded(child: _buildPickedItemsList()),
                      ],
                    ),
        ),
      ),
    );
  }
}

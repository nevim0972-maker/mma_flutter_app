import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

class ProductDetailPage extends StatefulWidget {
  final Map<String, dynamic> product;
  final String serverIp;
  final String? initialQuantity;

  const ProductDetailPage({super.key, required this.product, required this.serverIp, this.initialQuantity});

  @override
  State<ProductDetailPage> createState() => _ProductDetailPageState();
}

class _ProductDetailPageState extends State<ProductDetailPage> {
  late final TextEditingController _quantityController;
  late final FocusNode _quantityFocusNode;

  @override
  void initState() {
    super.initState();
    _quantityController = TextEditingController(text: widget.initialQuantity ?? '');
    _quantityFocusNode = FocusNode();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _quantityFocusNode.requestFocus();
    });
  }

  @override
  void didUpdateWidget(covariant ProductDetailPage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.product['ean']?.toString() != oldWidget.product['ean']?.toString() ||
        widget.initialQuantity != oldWidget.initialQuantity) {
      _quantityController.text = widget.initialQuantity ?? '';
    }
  }

  @override
  void dispose() {
    _quantityController.dispose();
    _quantityFocusNode.dispose();
    super.dispose();
  }

  String _buildImageUrl(String? imageValue) {
    if (imageValue == null || imageValue.isEmpty) {
      return '';
    }
    if (imageValue.startsWith('http://') || imageValue.startsWith('https://')) {
      return imageValue;
    }
    return 'http://${widget.serverIp}/media/$imageValue';
  }

  void _clearQuantityField() {
    _quantityController.clear();
    FocusScope.of(context).unfocus();
  }

  void _confirmQuantity() {
    final quantity = _quantityController.text.trim();
    if (quantity.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Zadejte prosím množství.')),
      );
      return;
    }

    final result = {
      if (widget.product['id'] != null) 'id': widget.product['id'],
      'ean': widget.product['ean']?.toString() ?? '',
      'name': widget.product['name']?.toString() ?? widget.product['destilat_name']?.toString() ?? '',
      'destilat_name': widget.product['destilat_name']?.toString() ?? widget.product['name']?.toString() ?? '',
      'max_volume': widget.product['max_volume']?.toString() ?? '',
      'quantity': quantity,
      'image': widget.product['image']?.toString() ?? widget.product['destilat_image']?.toString() ?? '',
    };
    _clearQuantityField();
    Navigator.of(context).pop(result);
  }

  @override
  Widget build(BuildContext context) {
    final product = widget.product;
    final name = product['name']?.toString() ?? product['destilat_name']?.toString() ?? 'Neznámý destilát';
    final category = product['category']?.toString();
    final year = product['year']?.toString();
    final description = product['description']?.toString();
    final imageUrl = _buildImageUrl(product['image']?.toString() ?? product['destilat_image']?.toString());
    final volume = product['max_volume']?.toString();

    return PopScope(
      onPopInvokedWithResult: (didPop, result) {
        if (didPop) {
          _clearQuantityField();
        }
      },
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Detail lahve'),
        ),
        body: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(16.0),
            child: SingleChildScrollView(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(name, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
                  if (volume != null && volume.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    Text('Objem láhve: $volume l', style: const TextStyle(fontSize: 16)),
                  ],
                  const SizedBox(height: 16),
                  if (imageUrl.isNotEmpty) ...[
                    Center(
                      child: Container(
                        height: 250,
                        width: 200,
                        decoration: BoxDecoration(
                          color: Theme.of(context).scaffoldBackgroundColor,
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: ClipRRect(
                          borderRadius: BorderRadius.circular(12),
                          child: Image.network(
                            imageUrl,
                            fit: BoxFit.contain,
                            loadingBuilder: (context, child, loadingProgress) {
                              if (loadingProgress == null) return child;
                              return const SizedBox(
                                height: 250,
                                width: 200,
                                child: Center(child: CircularProgressIndicator()),
                              );
                            },
                            errorBuilder: (context, error, stackTrace) {
                              return const Center(
                                child: Icon(Icons.broken_image, size: 80, color: Colors.grey),
                              );
                            },
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(height: 16),
                  ],
                  TextField(
                    controller: _quantityController,
                    focusNode: _quantityFocusNode,
                    autofocus: true,
                    keyboardType: const TextInputType.numberWithOptions(decimal: false),
                    textInputAction: TextInputAction.done,
                    inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                    decoration: const InputDecoration(
                      labelText: 'Množství',
                      border: OutlineInputBorder(),
                    ),
                    onSubmitted: (_) => _confirmQuantity(),
                  ),
                  const SizedBox(height: 12),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(
                      onPressed: _confirmQuantity,
                      child: const Text('Potvrdit'),
                    ),
                  ),
                  const SizedBox(height: 16),
                  if (category != null && category.isNotEmpty) ...[
                    Text('Kategorie: $category', style: const TextStyle(fontSize: 16)),
                    const SizedBox(height: 8),
                  ],
                  if (year != null && year.isNotEmpty) ...[
                    Text('Rok: $year', style: const TextStyle(fontSize: 16)),
                    const SizedBox(height: 8),
                  ],
                  if (description != null && description.isNotEmpty) ...[
                    const Text('Popis:', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                    const SizedBox(height: 8),
                    Text(description, style: const TextStyle(fontSize: 15)),
                  ],
                  if ((category == null || category.isEmpty) && (year == null || year.isEmpty) && (description == null || description.isEmpty)) ...[
                    const Text('Žádné další informace k tomuto destilátu nejsou k dispozici.'),
                  ],
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

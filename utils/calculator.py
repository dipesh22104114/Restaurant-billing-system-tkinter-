# utils/calculator.py - Billing and Tax Calculation Utilities

class BillingCalculator:
    def __init__(self):
        self.items = []
        self.discount_percent = 0.0
        self.service_charge_percent = 0.0
    
    def add_item(self, name, price, quantity, gst_rate):
        """Add item to bill calculation"""
        item = {
            'name': name,
            'price': float(price),
            'quantity': int(quantity),
            'gst_rate': float(gst_rate),
            'subtotal': float(price) * int(quantity)
        }
        
        # Calculate GST for this item
        item['gst_amount'] = (item['subtotal'] * item['gst_rate']) / 100
        item['total'] = item['subtotal'] + item['gst_amount']
        
        self.items.append(item)
        return item
    
    def remove_item(self, index):
        """Remove item by index"""
        if 0 <= index < len(self.items):
            return self.items.pop(index)
        return None
    
    def update_item_quantity(self, index, new_quantity):
        """Update quantity of an item"""
        if 0 <= index < len(self.items):
            item = self.items[index]
            item['quantity'] = int(new_quantity)
            item['subtotal'] = item['price'] * item['quantity']
            item['gst_amount'] = (item['subtotal'] * item['gst_rate']) / 100
            item['total'] = item['subtotal'] + item['gst_amount']
            return item
        return None
    
    def get_subtotal(self):
        """Calculate total before tax"""
        return sum(item['subtotal'] for item in self.items)
    
    def get_total_gst(self):
        """Calculate total GST amount"""
        return sum(item['gst_amount'] for item in self.items)
    
    def get_gst_breakdown(self):
        """Get GST breakdown by rate"""
        gst_breakdown = {}
        
        for item in self.items:
            rate = item['gst_rate']
            if rate not in gst_breakdown:
                gst_breakdown[rate] = {
                    'taxable_amount': 0,
                    'gst_amount': 0
                }
            
            gst_breakdown[rate]['taxable_amount'] += item['subtotal']
            gst_breakdown[rate]['gst_amount'] += item['gst_amount']
        
        return gst_breakdown
    
    def set_discount(self, discount_percent):
        """Set discount percentage"""
        self.discount_percent = max(0, min(100, float(discount_percent)))
    
    def get_discount_amount(self):
        """Calculate discount amount"""
        subtotal_with_gst = self.get_subtotal() + self.get_total_gst()
        return (subtotal_with_gst * self.discount_percent) / 100
    
    def set_service_charge(self, service_charge_percent):
        """Set service charge percentage"""
        self.service_charge_percent = max(0, float(service_charge_percent))
    
    def get_service_charge_amount(self):
        """Calculate service charge amount"""
        subtotal = self.get_subtotal()
        return (subtotal * self.service_charge_percent) / 100
    
    def get_final_total(self):
        """Calculate final total amount"""
        subtotal = self.get_subtotal()
        gst_total = self.get_total_gst()
        service_charge = self.get_service_charge_amount()
        discount = self.get_discount_amount()
        
        return subtotal + gst_total + service_charge - discount
    
    def get_bill_summary(self):
        """Get complete bill summary"""
        subtotal = self.get_subtotal()
        gst_total = self.get_total_gst()
        service_charge = self.get_service_charge_amount()
        discount = self.get_discount_amount()
        final_total = self.get_final_total()
        
        return {
            'items': self.items.copy(),
            'subtotal': subtotal,
            'gst_total': gst_total,
            'gst_breakdown': self.get_gst_breakdown(),
            'service_charge': service_charge,
            'discount_percent': self.discount_percent,
            'discount_amount': discount,
            'final_total': final_total,
            'item_count': len(self.items),
            'total_quantity': sum(item['quantity'] for item in self.items)
        }
    
    def clear_bill(self):
        """Clear all items from bill"""
        self.items = []
        self.discount_percent = 0.0
        self.service_charge_percent = 0.0
    
    def validate_bill(self):
        """Validate bill before processing"""
        errors = []
        
        if not self.items:
            errors.append("No items in the bill")
        
        for i, item in enumerate(self.items):
            if item['quantity'] <= 0:
                errors.append(f"Invalid quantity for item {i+1}: {item['name']}")
            
            if item['price'] <= 0:
                errors.append(f"Invalid price for item {i+1}: {item['name']}")
        
        if self.discount_percent < 0 or self.discount_percent > 100:
            errors.append("Discount percentage must be between 0 and 100")
        
        return len(errors) == 0, errors
    
    def format_currency(self, amount):
        """Format amount as currency"""
        return f"₹{amount:.2f}"
    
    def round_amount(self, amount, method='normal'):
        """Round amount based on method"""
        if method == 'up':
            return float(int(amount) + (1 if amount > int(amount) else 0))
        elif method == 'down':
            return float(int(amount))
        else:  # normal rounding
            return round(amount, 2)


class TaxCalculator:
    """Separate class for tax-related calculations"""
    
    GST_RATES = {
        'food_grains': 0,
        'essential_food': 0,
        'processed_food': 5,
        'restaurant_service': 5,
        'beverages': 12,
        'luxury_items': 18,
        'tobacco': 28
    }
    
    @staticmethod
    def calculate_gst(amount, rate):
        """Calculate GST for given amount and rate"""
        return (amount * rate) / 100
    
    @staticmethod
    def get_amount_without_gst(total_amount, gst_rate):
        """Extract base amount from total including GST"""
        return total_amount / (1 + (gst_rate / 100))
    
    @staticmethod
    def get_gst_from_total(total_amount, gst_rate):
        """Extract GST amount from total including GST"""
        base_amount = TaxCalculator.get_amount_without_gst(total_amount, gst_rate)
        return total_amount - base_amount
    
    @staticmethod
    def validate_gst_rate(rate):
        """Validate GST rate"""
        valid_rates = [0, 5, 12, 18, 28]
        return rate in valid_rates


class DiscountCalculator:
    """Handle different types of discounts"""
    
    @staticmethod
    def calculate_percentage_discount(amount, percentage):
        """Calculate percentage-based discount"""
        return (amount * percentage) / 100
    
    @staticmethod
    def calculate_flat_discount(amount, discount_amount):
        """Calculate flat discount"""
        return min(discount_amount, amount)  # Discount cannot exceed amount
    
    @staticmethod
    def calculate_tiered_discount(amount, tiers):
        """
        Calculate tiered discount
        tiers: list of tuples (min_amount, discount_percent)
        """
        applicable_discount = 0
        
        for min_amount, discount_percent in sorted(tiers, reverse=True):
            if amount >= min_amount:
                applicable_discount = discount_percent
                break
        
        return DiscountCalculator.calculate_percentage_discount(amount, applicable_discount)
    
    @staticmethod
    def calculate_quantity_discount(items, quantity_rules):
        """
        Calculate quantity-based discount
        quantity_rules: dict with item_name -> (min_qty, discount_percent)
        """
        total_discount = 0
        
        for item in items:
            item_name = item['name']
            quantity = item['quantity']
            
            if item_name in quantity_rules:
                min_qty, discount_percent = quantity_rules[item_name]
                if quantity >= min_qty:
                    discount = (item['subtotal'] * discount_percent) / 100
                    total_discount += discount
        
        return total_discount


# Example usage and test functions
def test_billing_calculator():
    """Test the billing calculator"""
    calc = BillingCalculator()
    
    # Add some test items
    calc.add_item("Pizza", 299, 2, 5)
    calc.add_item("Coke", 69, 3, 12)
    calc.add_item("Ice Cream", 89, 1, 5)
    
    # Set discount
    calc.set_discount(10)
    
    # Get summary
    summary = calc.get_bill_summary()
    
    print("Bill Summary:")
    print(f"Subtotal: {calc.format_currency(summary['subtotal'])}")
    print(f"GST: {calc.format_currency(summary['gst_total'])}")
    print(f"Discount: {calc.format_currency(summary['discount_amount'])}")
    print(f"Final Total: {calc.format_currency(summary['final_total'])}")
    
    return summary

if __name__ == "__main__":
    test_billing_calculator()
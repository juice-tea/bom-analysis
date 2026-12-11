# New Features: Category Breakdown & Part Modification

## Overview
You can now click on process categories to drill down into details and modify individual parts to compare original vs. modified COGS.

## How to Use

### 1. Click a Category
- Go to the **"Cost overview"** tab
- Scroll down to see buttons for each process category (e.g., "View Machined metal", "View Printed plastic")
- Click any category button to see all parts in that category

### 2. View Category Details
When you select a category, the **"Category Breakdown"** tab (new tab 6) displays:
- **Category metrics**: Total cost, number of parts, % of total BOM
- **Parts table** with:
  - Original process and cost
  - New process and new cost fields (editable)
  - Part description, quantity, vendor info
  - Unit of measure

### 3. Modify Parts
In the parts table, you can edit:
- **New Process**: Change to any manufacturing process from the dropdown
- **New Cost**: Enter a modified cost value (e.g., negotiated price, estimated cost of alternative process)

### 4. Compare Costs
The app automatically shows:
- **Original Category Cost**: Sum of all original part costs
- **Modified Category Cost**: Sum of all updated part costs
- **Savings**: Absolute and percentage savings
- **Impact on Total BOM**: Overall COGS impact
- **Visual comparison chart**: Shows both category and full BOM impact
- **Updated full BOM cost**: "Modified Full BOM Cost: $X,XXX.XX (vs original $X,XXX.XX)"

## Use Cases

### Scenario 1: Process Optimization
- Select "Machined metal" category
- Change some parts from "Machined metal" to "Printed plastic"
- Update costs to reflect new process expenses
- See immediate impact on total COGS

### Scenario 2: Supplier Negotiation
- Select a category
- Lower cost values to test impact of negotiated pricing
- Compare modified COGS to original
- Understand ROI of negotiation effort

### Scenario 3: Design Alternatives
- Select a category with high costs
- Try different process/cost combinations for individual parts
- Visualize how design changes affect COGS
- Export final modified BOM for further analysis

## Session Persistence
- Modifications persist during your session
- Switch between categories and tabs freely
- Use the "Back to overview" button to return to the overview without losing your modifications
- Refresh the page to reset all modifications

## Integration with Other Features
- Modified parts still appear in the "Part Pareto" and other analysis tabs
- Modifications apply to the same scope (Left leg only, Right leg only, Both legs, or Full clinical kit)
- Use alongside the "Scale simulator" tab to model volume and process cost impacts

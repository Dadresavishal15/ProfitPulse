# Power BI Data Model - ProfitPulse

## Star Schema
Fact tables: FactSales (order_items), FactOrders, FactReturns, FactMarketing, FactInventory, FactExpenses.
Dimensions: DimCustomer, DimProduct, DimDate, DimRegion, DimChannel.

## Relationships
- FactSales[order_id] -> FactOrders[order_id] (many-to-one)
- FactOrders[customer_id] -> DimCustomer[customer_id]
- FactSales[product_id] -> DimProduct[product_id]
- FactOrders[city] -> DimRegion[city]
- FactOrders[sales_channel] -> DimChannel[channel_name]
- FactReturns[order_id] -> FactOrders[order_id]
- FactReturns[order_item_id] -> FactSales[order_item_id]
- FactInventory[product_id] -> DimProduct[product_id]
- FactMarketing[campaign_region] -> DimRegion[city/region]
- All date columns -> DimDate[date_key]

## Date Table
Create a calendar table with Year, Quarter, Month, MonthName, Week, Day, IsWeekend.

## Naming
Use PascalCase for tables, snake_case for columns in source, Title Case for measures.

## Notes
- Use single-direction relationships.
- Mark DimDate as date table.
- Only synthetic data.

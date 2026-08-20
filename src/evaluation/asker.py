from src.rag.ask import ask_model
import json
import time

datos_eval = {
    "preguntas": [
        # --- DIRECT FACTUAL QUESTIONS (8) ---
        "Who are the executives or board members that sign Apple Inc.'s 10-K annual report for the 2025 fiscal year?",
        "What main product categories does Apple Inc. market according to its business description in the report?",
        "What digital and subscription services does Apple offer to its customers?",
        "What are the risks associated with Apple's global supply chain and product manufacturing mentioned in the report?",
        "Through which channels does Apple distribute its products and services, and what percentage of net sales did each channel represent in 2025?",
        "What impact did the European Commission's 'State Aid Decision' have on Apple's finances during the 2024 fiscal year?",
        "How many shares were initially authorized for issuance under the '2022 Employee Stock Plan' when it was approved?",
        "What are the interest rates and maturity years of the notes issued by Apple in its '2025 debt issuance'?",
        
        # --- FINANCIAL TABLE QUESTIONS (8) ---
        "What were the 'Total net sales' and 'Gross margin' reported by Apple for the fiscal year ended September 27, 2025?",
        "How much were Apple's total operating expenses in fiscal year 2025, and how are they broken down into research and development (R&D), and selling, general, and administrative (SG&A) expenses?",
        "What were Apple's 'Basic and Diluted Earnings Per Share' in fiscal year 2025?",
        "According to the Products and Services Performance table, what were the net sales generated specifically by the iPhone segment during fiscal years 2024 and 2025?",
        "What was the amount of 'Cash used in financing activities' for fiscal year 2025, and how much cash was paid in dividends and dividend equivalents that same year?",
        "According to the consolidated balance sheet, what was the value of Apple's 'Total assets' as of September 27, 2025, and how does it compare to the 'Total liabilities' reported on the same date?",
        "How many shares did Apple repurchase ('Common stock repurchased') during fiscal year 2025, and what was the total value of those repurchases according to the Consolidated Statement of Shareholders' Equity?",
        "What was the 'Gross margin percentage' for Apple's Services category in fiscal years 2023, 2024, and 2025?",
        
        # --- MULTI-CONTEXT / COMPARATIVE QUESTIONS (5) ---
        "Comparing the 'Segment Operating Performance' by region, how did net sales evolve in the 'Americas' region versus the 'Greater China' region between 2024 and 2025, and what factors drove these results?",
        "In the analysis of the company's 'Lease Liabilities' and 'Term Debt' as of September 27, 2025, which represents a larger non-current (long-term) financial obligation for Apple?",
        "Analyzing the gross margin of the 'Products' category against the gross margin of 'Services' in 2025, which contributed a larger absolute dollar amount to Apple's total gross margin, and which has the higher percentage margin?",
        "How does the percentage growth in research and development (R&D) spending between 2024 and 2025 compare to the percentage growth of net sales in the Services category over the same period?",
        "Considering the composition of net 'Deferred Tax Assets' versus total 'Deferred Tax Liabilities' for fiscal year 2025, does Apple have a net deferred tax asset or liability position, and what does this net difference amount to?",
        
        # --- SUMMARY / GENERAL UNDERSTANDING QUESTIONS (4) ---
        "According to the risk factors and business discussions, why is it critical for Apple to make large investments in research and development (R&D), and what could be the consequences if these investments fail to achieve expected returns?",
        "How does Apple's report describe its dependence on third-party suppliers for component manufacturing, and what are the geopolitical and macroeconomic risks associated with this practice?",
        "Summarize the general trend of Apple's cumulative total shareholder returns compared to the S&P 500 and Dow Jones U.S. Technology Total Stock Market Index over the last five years (September 2020 to September 2025).",
        "Based on the revenue and margin breakdown in the 10-K, briefly describe how the economic balance between physical device sales ('Products') and its ecosystem ('Services') has evolved between 2023 and 2025."
    ],
    "respuestas_correctas": [
        # --- DIRECT FACTUAL ANSWERS (8) ---
        "Apple Inc.'s 10-K annual report for the 2025 fiscal year is signed by Timothy D. Cook (Chief Executive Officer and Director), Kevan Parekh (Senior Vice President, Chief Financial Officer), Chris Kondo (Senior Director of Corporate Accounting), and directors Wanda Austin, Alex Gorsky, Andrea Jung, Arthur D. Levinson (Chair of the Board), Monica Lozano, Ronald D. Sugar, and Susan L. Wagner[cite: 1].",
        "According to the report, Apple designs, manufactures, and markets the following main hardware categories: iPhone (smartphones), Mac (personal computers), iPad (multipurpose tablets), and the 'Wearables, Home and Accessories' category (which includes smartwatches like Apple Watch, wireless headphones like AirPods, spatial computers like Apple Vision Pro, and smart home devices like Apple TV and HomePod)[cite: 1].",
        "Apple offers platforms such as the App Store to download applications and digital content, as well as subscription services including: Apple Arcade (games), Apple Fitness+ (personalized fitness service), Apple Music (on-demand listening and radio experience), Apple News+ (news and magazine service), and Apple TV (exclusive original content and live sports)[cite: 1].",
        "Apple's global supply chain is large and complex. The report identifies as a primary risk that a significant majority of manufacturing and assembly is performed by outsourcing partners located primarily in mainland China, India, Japan, South Korea, Taiwan, and Vietnam, in addition to sourcing from partners and facilities located in the US. These operations are exposed to risks such as trade restrictions (tariffs or export controls), geopolitical tensions, natural disasters, industrial accidents, pandemics, and disruptions in the supply of single or limited-source components, which could increase costs and limit product availability[cite: 1].",
        "Apple sells its products directly to consumers through its physical retail and online stores, as well as its direct sales force. It also uses indirect distribution channels such as third-party cellular network carriers and other resellers. In fiscal year 2025, sales through direct channels accounted for 40% of total net sales, while indirect channels accounted for 60%[cite: 1].",
        "During the fourth quarter of 2024, as a result of the European Court of Justice confirming the 'State Aid Decision', Apple recorded a one-time income tax charge of $10.2 billion net. This represented $15.8 billion payable to Ireland (via release of amounts held in escrow), partially offset by a US foreign tax credit of $4.8 billion and a decrease in unrecognized tax benefits of $823 million[cite: 1].",
        "When the '2022 Employee Stock Plan' was approved on March 4, 2022, a maximum of approximately 1.3 billion shares were authorized for issuance through various forms of compensation such as RSUs, stock grants, performance-based awards, stock options, and stock appreciation rights[cite: 1].",
        "In the 2025 debt issuance, Apple issued fixed-rate notes ranging from 4.000% to 4.750%, with maturities falling between calendar years 2028 and 2035[cite: 1].",
        
        # --- FINANCIAL TABLE ANSWERS (8) ---
        "For the fiscal year ended September 27, 2025, Apple reported 'Total net sales' of $416,161 million and a 'Total gross margin' of $195,201 million[cite: 1].",
        "Apple's total operating expenses in fiscal year 2025 amounted to $62,151 million. These are broken down into $34,550 million allocated to research and development (R&D), and $27,601 million allocated to selling, general, and administrative expenses (SG&A)[cite: 1].",
        "In fiscal year 2025, Apple's 'Basic earnings per share' was $7.49, while its 'Diluted earnings per share' was $7.46[cite: 1].",
        "Net sales generated by the iPhone segment were $201,183 million in fiscal year 2024, and increased to $209,586 million for fiscal year 2025[cite: 1].",
        "In fiscal year 2025, the 'Cash used in financing activities' was $120,686 million. Within that cash flow, payments for dividends and dividend equivalents amounted to $15,421 million[cite: 1].",
        "As of September 27, 2025, Apple's 'Total assets' amounted to $359,241 million. This figure exceeds its 'Total liabilities' reported on the same date, which totaled $285,508 million[cite: 1].",
        "During fiscal year 2025, Apple repurchased 401,672 thousand shares (i.e., approximately 401.67 million shares), whose dollar value involved a capital outflow of $90,052 million according to the 'Common stock repurchased' line item[cite: 1].",
        "The gross margin percentage for Apple's Services category showed constant growth over the past three years, being 70.8% in fiscal year 2023, 73.9% in fiscal year 2024, and achieving 75.4% in fiscal year 2025[cite: 1].",
        
        # --- MULTI-CONTEXT / COMPARATIVE ANSWERS (5) ---
        "Net sales in the 'Americas' region increased by 7% between 2024 and 2025 (from $167,045 million to $178,353 million), primarily driven by higher net sales of iPhone and Services, despite the unfavorable year-over-year impact of foreign currencies relative to the US dollar. Conversely, sales in 'Greater China' decreased by 4% in the same period (dropping from $66,952 million to $64,377 million), which was primarily due to lower net sales of iPhone, partially offset by higher net sales of Mac[cite: 1].",
        "As of September 27, 2025, 'Term Debt' represents a significantly larger non-current (long-term) financial obligation for Apple than leases. The total non-current portion of term debt is $78,328 million. In contrast, non-current lease liabilities ('Other non-current liabilities') combine operating leases ($10,911 million) and finance leases ($692 million), totaling only $11,603 million long-term[cite: 1].",
        "In 2025, the 'Products' category generated a larger absolute gross margin in dollars ($112,887 million compared to the $82,314 million generated by 'Services'). However, the 'Services' category has a considerably higher percentage margin (75.4%), compared to the 'Products' gross margin percentage which reached 36.8%[cite: 1].",
        "Both areas showed increases, but Services net sales percentage growth was higher. Research and development (R&D) spending grew by 10% between 2024 and 2025 (from $31,370 million to $34,550 million), driven by increases in headcount-related expenses and infrastructure-related costs. On the other hand, Services net sales saw a higher growth rate of 14% (from $96,169 million to $109,158 million), primarily due to higher net sales from advertising, the App Store, and cloud services[cite: 1].",
        "For fiscal year 2025, Apple maintains a net deferred tax asset position. According to the 'Deferred Tax Assets and Liabilities' table, total deferred tax assets, net (after subtracting an $10,966 million valuation allowance) totaled $27,451 million. As its total deferred tax liabilities are $7,471 million, Apple has a final net deferred tax asset of $19,980 million[cite: 1].",
        
        # --- SUMMARY / GENERAL UNDERSTANDING ANSWERS (4) ---
        "Apple competes in highly competitive global markets characterized by rapid technological advances, short product life cycles, and aggressive competition (in both innovation and pricing). The report emphasizes that for Apple to successfully compete and differentiate its business, it must make significant investments in R&D to ensure the continual and timely flow of innovative new products, services, and technologies. The consequences of these investments failing to achieve expected returns imply failing to develop and market new products successfully, which would cause market share losses, downward pressure on margins, and material adverse impacts on its business, financial condition, and competitive advantage[cite: 1].",
        "Apple relies largely on outsourcing partners and third-party suppliers for the manufacturing and assembly of critical components, operating with single or limited sources and with highly concentrated facilities outside the US (mainly mainland China, India, Japan, South Korea, Taiwan, and Vietnam). This practice brings substantial geopolitical risks such as trade restrictions (e.g., increased US tariffs and retaliatory measures), vulnerability to global tensions or conflict, and macroeconomic risks like pandemics, natural disasters, or industry-wide component shortages. Any disruption would force Apple to undertake expensive and time-consuming supply chain restructuring and suffer significant inventory and sales losses[cite: 1].",
        "Over a five-year period ending in September 2025, assuming a $100 investment with dividend reinvestment, Apple demonstrated positive performance, outperforming the S&P 500 index but falling short of the specific technology sector index. The investment in Apple generated a 134% return (reaching $234), which exceeded the S&P 500 index's 117% return (reaching $217). However, the Dow Jones U.S. Technology Total Stock Market Index led the growth with a cumulative return of 187% (reaching $287)[cite: 1].",
        "The economic balance has shown a transition towards greater profitability anchored in the digital ecosystem ('Services'), although the sale of physical devices ('Products') remains the highest volume revenue component. Between 2023 and 2025, hardware products showed moderate growth or declines (iPhone net sales grew 4.5% and the Wearables category decreased by 10%). In contrast, 'Services' category net sales grew strongly by 28% (from $85,200 million to $109,158 million). Additionally, the gross margin percentage of Services reached 75.4% in 2025, becoming a profitability pillar far superior to the Products gross margin percentage (36.8%)[cite: 1]."
    ]
}

respuestas_agente = []
contextos_agente = []

print("Generando respuestas del agente...")
for pregunta in datos_eval["preguntas"]:
    datos_agente = ask_model(pregunta)
    respuestas_agente.append(datos_agente["respuesta"])
    
    ctx = datos_agente["contexto"]
    if isinstance(ctx, str):
        ctx = [ctx]
    elif isinstance(ctx, list):
        ctx = [str(c) for c in ctx]
    else:
        ctx = [str(ctx)]
        
    contextos_agente.append(ctx)

    time.sleep(25)

datos_ragas = {
    "user_input": datos_eval["preguntas"],           
    "response": respuestas_agente,                   
    "retrieved_contexts": contextos_agente,          
    "reference": datos_eval["respuestas_correctas"]  
}

archivo_salida = "resultados_agente.json"
with open(archivo_salida, "w", encoding="utf-8") as f:
    json.dump(datos_ragas, f, ensure_ascii=False, indent=4)

print(f"\n¡Proceso finalizado! Los resultados se han guardado exitosamente en '{archivo_salida}'.")
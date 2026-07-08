<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fw="http://www.formware.de/fox" xmlns:xs="http://www.w3.org/2001/XMLSchema" version="1.0">
<xsl:output method="text"/>

<xsl:template match="/">
<xsl:variable name="AccountGrundgebühr">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/KTO_BEL/KTO/GGB_ZUS/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="AccountZusatzleistungen">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/KTO_BEL/KTO/ZSL_ZUS/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="AccountGuthaben">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/KTO_BEL/KTO/RAB_ZUS/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="AccountKorrektur">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/RECHNUNG/FORMAT/KTO_BEL/KTO/KOR_ZUS/AKT_GUN/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="ContractGrundgebühr">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/SI_BEL/SI/GGB_ZUS/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="ContractVerbindungen">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/SI_BEL/SI/VER_ZUS/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="ContractEntertainment">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/SI_BEL/SI/ENT_ZUS/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="ContractAnbieter">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/SI_BEL/SI/GES_TPC"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="ContractZusatzleistungen">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/SI_BEL/SI/ZSL_ZUS/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="ContractGuthaben">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/SI_BEL/SI/RAB_ZUS/GES"/>
	</xsl:call-template>
</xsl:variable>
<xsl:variable name="ContractKorrektur">
	<xsl:call-template name="SpringReplaceQuotation">
		<xsl:with-param name="text" select="PSI/FORMAT/SI_BEL/SI/KOR_ZUS/AKT_GUN/GES"/>
	</xsl:call-template>
</xsl:variable>

[
<xsl:for-each select="PSI/RECHNUNG"><xsl:if test="(position( )) != 1">,</xsl:if>
	{
		"BillingNumber":<xsl:call-template name="Null">
							<xsl:with-param name="v" select="REC_ZUS/R_NUM_RST"/>
						</xsl:call-template>,
		"AccountNumber":<xsl:call-template name="Null">
							<xsl:with-param name="v" select="KUN_ZUS/K_NUM"/>
						</xsl:call-template>,
		"BillDate":<xsl:call-template name="ConvertDateToUnixtime">
						<xsl:with-param name="mydate" select="REC_DAT"/>
					</xsl:call-template>,
		"StatementDate":<xsl:call-template name="ConvertDateToUnixtime">
							<xsl:with-param name="mydate" select="REC_ZUS/R_DAT"/>
						</xsl:call-template>,
		"BeginBillCycleDate":<xsl:call-template name="ConvertDateToUnixtime">
								<xsl:with-param name="mydate" select="REC_ZUS/R_VON"/>
							</xsl:call-template>,
		"EndBillCycleDate":<xsl:call-template name="ConvertDateToUnixtime">
								<xsl:with-param name="mydate" select="REC_ZUS/R_BIS"/>
							</xsl:call-template>,
		"PaymentDueDate":<xsl:call-template name="ConvertDateToUnixtime">
							<xsl:with-param name="mydate" select="ZAH_ZUS/ZIE_DAT"/>
						</xsl:call-template>,
		"AccountBillAmountNet":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="REC_ZUS/AKTUELL/AKT_GES_N"/>
								</xsl:call-template>,
		"AccountBillAmountGross":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="REC_ZUS/AKTUELL/AKT_GES_BRU"/>
								</xsl:call-template>,
		"AccountBilltTaxAmount":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="MWS_ZUS/AKTUELL/MWS/BET"/>
								</xsl:call-template>,
		"AccountThirdPartyCharge":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="REC_ZUS/AKTUELL/AKT_GES_TPC"/>
								</xsl:call-template>,
		"AccountTotalBill":<xsl:variable name="AccountTotalBill" select="REC_ZUS/R_GUT"/><xsl:variable name="AccountTotalBill2" select="REC_ZUS/R_GES"/>
										<xsl:choose>
											<xsl:when test="$AccountTotalBill != ''">
												<xsl:call-template name="ConvertNumber">
													<xsl:with-param name="mynumber" select="$AccountTotalBill"/>
												</xsl:call-template>
											</xsl:when>
											<xsl:when test="$AccountTotalBill2 != ''">
												<xsl:call-template name="ConvertNumber">
													<xsl:with-param name="mynumber" select="$AccountTotalBill2"/>
												</xsl:call-template>
											</xsl:when>
											<xsl:otherwise>null</xsl:otherwise>
										</xsl:choose>,
		"AccountTotalBillGuthaben":<xsl:call-template name="ConvertNumber">
										<xsl:with-param name="mynumber" select="REC_ZUS/R_GUT"/>
									</xsl:call-template>,
		"EVNType":<xsl:variable name="EVNType">
						<xsl:call-template name="SpringReplaceQuotation">
							<xsl:with-param name="text" select="REC_ZUS/EVN_TYP"/>
					</xsl:call-template>
					</xsl:variable>
				<xsl:call-template name="Null">
					<xsl:with-param name="v" select="$EVNType"/>
				</xsl:call-template>,
		"BillItemAccountLevel":[
		<xsl:for-each select="KTO_BEL/KTO">
				<xsl:if test="GGB_ZUS/GGB">
				<xsl:for-each select="GGB_ZUS/GGB"><xsl:if test="(position( )) != 1">,</xsl:if>{
					"Category":<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$AccountGrundgebühr"/>
								</xsl:call-template>,
					"Name":<xsl:variable name="Name">
								<xsl:call-template name="SpringReplaceQuotation">
									<xsl:with-param name="text" select="NAM"/>
								</xsl:call-template>
							</xsl:variable>
							<xsl:call-template name="Null">
								<xsl:with-param name="v" select="$Name"/>
							</xsl:call-template>,
					"GrossValue":<xsl:choose>
									<xsl:when test="BET_BRU != ''">
										<xsl:call-template name="ConvertNumber">
											<xsl:with-param name="mynumber" select="BET_BRU"/>
										</xsl:call-template>
									</xsl:when>
									<xsl:otherwise>
										<xsl:call-template name="ConvertNumber">
											<xsl:with-param name="mynumber" select="BET"/>
										</xsl:call-template>
									</xsl:otherwise>
							    </xsl:choose>,
					"NetValue":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="BET"/>
								</xsl:call-template>,
					"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
					"InclusiveTax":<xsl:call-template name="YNTax">
										<xsl:with-param name="taxperc" select="MWS_SAT"/>
									</xsl:call-template>,
					"DiscountEndDate":null
				}</xsl:for-each>
				</xsl:if>
				<xsl:if test="ZSL_ZUS/ZSL">
				<xsl:if test="GGB_ZUS/GGB">,</xsl:if>
				<xsl:for-each select="ZSL_ZUS/ZSL"><xsl:if test="(position( )) != 1">,</xsl:if>{
					"Category":<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$AccountZusatzleistungen"/>
								</xsl:call-template>,
					"Name":<xsl:variable name="Name">
								<xsl:call-template name="SpringReplaceQuotation">
									<xsl:with-param name="text" select="NAM"/>
								</xsl:call-template>
							</xsl:variable>
							<xsl:call-template name="Null">
								<xsl:with-param name="v" select="$Name"/>
							</xsl:call-template>,
					"GrossValue":<xsl:choose>
									<xsl:when test="BET_BRU != ''">
										<xsl:call-template name="ConvertNumber">
											<xsl:with-param name="mynumber" select="BET_BRU"/>
										</xsl:call-template>
									</xsl:when>
									<xsl:otherwise>
										<xsl:call-template name="ConvertNumber">
											<xsl:with-param name="mynumber" select="BET"/>
										</xsl:call-template>
									</xsl:otherwise>
							    </xsl:choose>,
					"NetValue":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="BET"/>
								</xsl:call-template>,
					"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
					"InclusiveTax":<xsl:call-template name="YNTax">
										<xsl:with-param name="taxperc" select="MWS_SAT"/>
									</xsl:call-template>,
					"DiscountEndDate":null
				}</xsl:for-each>
				</xsl:if>
				<xsl:if test="RAB_ZUS/RAB">
				<xsl:if test="GGB_ZUS/GGB or ZSL_ZUS/ZSL">,</xsl:if>
				<xsl:for-each select="RAB_ZUS/RAB"><xsl:if test="(position( )) != 1">,</xsl:if>{
					"Category":<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$AccountGuthaben"/>
								</xsl:call-template>,
					"Name":<xsl:variable name="Name">
								<xsl:call-template name="SpringReplaceQuotation">
									<xsl:with-param name="text" select="NAM"/>
								</xsl:call-template>
							</xsl:variable>
							<xsl:call-template name="Null">
								<xsl:with-param name="v" select="$Name"/>
							</xsl:call-template>,
					"GrossValue":<xsl:choose>
									<xsl:when test="BET_BRU != ''">
										<xsl:call-template name="ConvertNumber">
											<xsl:with-param name="mynumber" select="BET_BRU"/>
										</xsl:call-template>
									</xsl:when>
									<xsl:otherwise>
										<xsl:call-template name="ConvertNumber">
											<xsl:with-param name="mynumber" select="BET"/>
										</xsl:call-template>
									</xsl:otherwise>
							    </xsl:choose>,
					"NetValue":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="BET"/>
								</xsl:call-template>,
					"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
					"InclusiveTax":<xsl:call-template name="YNTax">
										<xsl:with-param name="taxperc" select="MWS_SAT"/>
									</xsl:call-template>,
					"DiscountEndDate":<xsl:call-template name="ConvertDateToUnixtime">
											<xsl:with-param name="mydate" select="BIS"/>
										</xsl:call-template>
				}</xsl:for-each>
				</xsl:if>
				<xsl:if test="KOR_ZUS/AKT_GUN/KOR">
				<xsl:if test="GGB_ZUS/GGB or ZSL_ZUS/ZSL or RAB_ZUS/RAB">,</xsl:if>
				<xsl:for-each select="KOR_ZUS/AKT_GUN/KOR"><xsl:if test="(position( )) != 1">,</xsl:if>{
					"Category":<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$AccountKorrektur"/>
								</xsl:call-template>,
					"Name":<xsl:variable name="Name">
								<xsl:call-template name="SpringReplaceQuotation">
									<xsl:with-param name="text" select="NAM"/>
								</xsl:call-template>
							</xsl:variable>
							<xsl:call-template name="Null">
								<xsl:with-param name="v" select="$Name"/>
							</xsl:call-template>,
					"GrossValue":<xsl:choose>
									<xsl:when test="BET_BRU != ''">
										<xsl:call-template name="ConvertNumber">
											<xsl:with-param name="mynumber" select="BET_BRU"/>
										</xsl:call-template>
									</xsl:when>
									<xsl:otherwise>
										<xsl:call-template name="ConvertNumber">
											<xsl:with-param name="mynumber" select="BET"/>
										</xsl:call-template>
									</xsl:otherwise>
							    </xsl:choose>,
					"NetValue":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="BET"/>
								</xsl:call-template>,
					"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
					"InclusiveTax":<xsl:call-template name="YNTax">
										<xsl:with-param name="taxperc" select="MWS_SAT"/>
									</xsl:call-template>,
					"DiscountEndDate":null
				}
				</xsl:for-each>
				</xsl:if>
				</xsl:for-each>],
		"Contracts":[<xsl:for-each select="SI_BEL/SI"><xsl:if test="(position( )) != 1">,</xsl:if>{
			"ContractMSISDN":<xsl:call-template name="ConvertMSISDN">
								<xsl:with-param name="msisdn" select="M_NUM"/>
							</xsl:call-template>,
			"ContractBillValue":<xsl:call-template name="ConvertNumber">
									<xsl:with-param name="mynumber" select="GES_SI"/>
								</xsl:call-template>,
			"ContractLevelBillItems":[<xsl:if test="GGB_ZUS">
					<xsl:for-each select="GGB_ZUS/GGB"><xsl:if test="(position( )) != 1">,</xsl:if>{
						"Category":<xsl:call-template name="Null">
										<xsl:with-param name="v" select="$ContractGrundgebühr"/>
									</xsl:call-template>,
						"Name":<xsl:variable name="Name">
									<xsl:call-template name="SpringReplaceQuotation">
										<xsl:with-param name="text" select="NAM"/>
									</xsl:call-template>
								</xsl:variable>
								<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$Name"/>
								</xsl:call-template>,
						"GrossValue":<xsl:choose>
										<xsl:when test="BET_BRU != ''">
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="BET_BRU"/>
											</xsl:call-template>
										</xsl:when>
										<xsl:otherwise>
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="BET"/>
											</xsl:call-template>
										</xsl:otherwise>
								    </xsl:choose>,
						"NetValue":<xsl:call-template name="ConvertNumber">
										<xsl:with-param name="mynumber" select="BET"/>
									</xsl:call-template>,
						"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
						"InclusiveTax":<xsl:call-template name="YNTax">
											<xsl:with-param name="taxperc" select="MWS_SAT"/>
										</xsl:call-template>,
						"DiscountEndDate":null
					}
					</xsl:for-each>
					</xsl:if>
					<xsl:if test="VER_ZUS/GRPREF">
					<xsl:if test="GGB_ZUS/GGB">,</xsl:if>
					<xsl:for-each select="VER_ZUS/GRPREF"><xsl:if test="(position( )) != 1">,</xsl:if>{
						"Category":<xsl:call-template name="Null">
										<xsl:with-param name="v" select="$ContractVerbindungen"/>
									</xsl:call-template>,
						"Name":<xsl:variable name="Name">
									<xsl:call-template name="SpringReplaceQuotation">
										<xsl:with-param name="text" select="NAM"/>
									</xsl:call-template>
								</xsl:variable>
								<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$Name"/>
								</xsl:call-template>,
						"GrossValue":<xsl:choose>
										<xsl:when test="GES_BRU != ''">
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="GES_BRU"/>
											</xsl:call-template>
										</xsl:when>
										<xsl:otherwise>
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="GES"/>
											</xsl:call-template>
										</xsl:otherwise>
								    </xsl:choose>,
						"NetValue":<xsl:call-template name="ConvertNumber">
										<xsl:with-param name="mynumber" select="GES"/>
									</xsl:call-template>,
						"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
						"InclusiveTax":<xsl:call-template name="YNTax">
											<xsl:with-param name="taxperc" select="MWS_SAT"/>
										</xsl:call-template>,
						"DiscountEndDate":null
					}
					</xsl:for-each>
					</xsl:if>
					<xsl:if test="ENT_ZUS">
					<xsl:if test="GGB_ZUS/GGB or VER_ZUS/GRPREF">,</xsl:if>
					<xsl:for-each select="ENT_ZUS"><xsl:if test="(position( )) != 1">,</xsl:if>{
						"Category":<xsl:call-template name="Null">
										<xsl:with-param name="v" select="$ContractEntertainment"/>
									</xsl:call-template>,
						"Name":<xsl:variable name="Name">
									<xsl:call-template name="SpringReplaceQuotation">
										<xsl:with-param name="text" select="NAM"/>
									</xsl:call-template>
								</xsl:variable>
								<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$Name"/>
								</xsl:call-template>,
						"GrossValue":<xsl:choose>
										<xsl:when test="GES_BRU != ''">
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="GES_BRU"/>
											</xsl:call-template>
										</xsl:when>
										<xsl:otherwise>
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="GES"/>
											</xsl:call-template>
										</xsl:otherwise>
								    </xsl:choose>,
						"NetValue":<xsl:call-template name="ConvertNumber">
										<xsl:with-param name="mynumber" select="GES"/>
									</xsl:call-template>,
						"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
						"InclusiveTax":<xsl:call-template name="YNTax">
											<xsl:with-param name="taxperc" select="MWS_SAT"/>
										</xsl:call-template>,
						"DiscountEndDate":null
					}
					</xsl:for-each>
					</xsl:if>
					<xsl:if test="TPC/VER_ZUS">
					<xsl:if test="GGB_ZUS/GGB or VER_ZUS/GRPREF or ENT_ZUS">,</xsl:if>
					<xsl:for-each select="TPC/VER_ZUS"><xsl:if test="(position( )) != 1">,</xsl:if>{
						"Category":<xsl:call-template name="Null">
										<xsl:with-param name="v" select="$ContractAnbieter"/>
									</xsl:call-template>,
						"Name":null,
						"GrossValue":<xsl:call-template name="ConvertNumber">
										<xsl:with-param name="mynumber" select="GES_TPC_BRU"/>
									</xsl:call-template>,
						"NetValue":null,
						"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
						"InclusiveTax":<xsl:call-template name="YNTax">
											<xsl:with-param name="taxperc" select="MWS_SAT"/>
										</xsl:call-template>,
						"DiscountEndDate":null
					}
					</xsl:for-each>
					</xsl:if>
					<xsl:if test="ZSL_ZUS/ZSL">
					<xsl:if test="GGB_ZUS/GGB or VER_ZUS/GRPREF or ENT_ZUS or TPC/VER_ZUS">,</xsl:if>
					<xsl:for-each select="ZSL_ZUS/ZSL"><xsl:if test="(position( )) != 1">,</xsl:if>{
						"Category":<xsl:call-template name="Null">
										<xsl:with-param name="v" select="$ContractZusatzleistungen"/>
									</xsl:call-template>,
						"Name":<xsl:variable name="Name">
									<xsl:call-template name="SpringReplaceQuotation">
										<xsl:with-param name="text" select="NAM"/>
									</xsl:call-template>
								</xsl:variable>
								<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$Name"/>
								</xsl:call-template>,
						"GrossValue":<xsl:choose>
										<xsl:when test="BET_BRU != ''">
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="BET_BRU"/>
											</xsl:call-template>
										</xsl:when>
										<xsl:otherwise>
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="BET"/>
											</xsl:call-template>
										</xsl:otherwise>
								    </xsl:choose>,
						"NetValue":<xsl:call-template name="ConvertNumber">
										<xsl:with-param name="mynumber" select="BET"/>
									</xsl:call-template>,
						"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
						"InclusiveTax":<xsl:call-template name="YNTax">
											<xsl:with-param name="taxperc" select="MWS_SAT"/>
										</xsl:call-template>,
						"DiscountEndDate":null
					}
					</xsl:for-each>
					</xsl:if>
					<xsl:if test="RAB_ZUS/RAB">
					<xsl:if test="GGB_ZUS/GGB or VER_ZUS/GRPREF or ENT_ZUS or TPC/VER_ZUS or ZSL_ZUS/ZSL">,</xsl:if>
					<xsl:for-each select="RAB_ZUS/RAB"><xsl:if test="(position( )) != 1">,</xsl:if>{
						"Category":<xsl:call-template name="Null">
										<xsl:with-param name="v" select="$ContractGuthaben"/>
									</xsl:call-template>,
						"Name":<xsl:variable name="Name">
									<xsl:call-template name="SpringReplaceQuotation">
										<xsl:with-param name="text" select="NAM"/>
									</xsl:call-template>
								</xsl:variable>
								<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$Name"/>
								</xsl:call-template>,
						"GrossValue":<xsl:choose>
										<xsl:when test="BET_BRU != ''">
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="BET_BRU"/>
											</xsl:call-template>
										</xsl:when>
										<xsl:otherwise>
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="BET"/>
											</xsl:call-template>
										</xsl:otherwise>
								    </xsl:choose>,
						"NetValue":<xsl:call-template name="ConvertNumber">
										<xsl:with-param name="mynumber" select="BET"/>
									</xsl:call-template>,
						"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
						"InclusiveTax":<xsl:call-template name="YNTax">
											<xsl:with-param name="taxperc" select="MWS_SAT"/>
										</xsl:call-template>,
						"DiscountEndDate":<xsl:call-template name="ConvertDateToUnixtime">
											<xsl:with-param name="mydate" select="BIS"/>
										</xsl:call-template>
					}
					</xsl:for-each>
					</xsl:if>
					<xsl:if test="KOR_ZUS/AKT_GUN/KOR">
					<xsl:if test="GGB_ZUS/GGB or VER_ZUS/GRPREF or ENT_ZUS or TPC/VER_ZUS or ZSL_ZUS/ZSL or RAB_ZUS/RAB">,</xsl:if>
					<xsl:for-each select="KOR_ZUS/AKT_GUN/KOR"><xsl:if test="(position( )) != 1">,</xsl:if>{
						"Category":<xsl:call-template name="Null">
										<xsl:with-param name="v" select="$ContractKorrektur"/>
									</xsl:call-template>,
						"Name":<xsl:variable name="Name">
									<xsl:call-template name="SpringReplaceQuotation">
										<xsl:with-param name="text" select="NAM"/>
									</xsl:call-template>
								</xsl:variable>
								<xsl:call-template name="Null">
									<xsl:with-param name="v" select="$Name"/>
								</xsl:call-template>,
						"GrossValue":<xsl:choose>
										<xsl:when test="BET_BRU != ''">
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="BET_BRU"/>
											</xsl:call-template>
										</xsl:when>
										<xsl:otherwise>
											<xsl:call-template name="ConvertNumber">
												<xsl:with-param name="mynumber" select="BET"/>
											</xsl:call-template>
										</xsl:otherwise>
								    </xsl:choose>,
						"NetValue":<xsl:call-template name="ConvertNumber">
										<xsl:with-param name="mynumber" select="BET"/>
									</xsl:call-template>,
						"TaxPerc":<xsl:call-template name="ConvertPercent">
									<xsl:with-param name="mypercent" select="MWS_SAT"/>
								</xsl:call-template>,
						"InclusiveTax":<xsl:call-template name="YNTax">
											<xsl:with-param name="taxperc" select="MWS_SAT"/>
										</xsl:call-template>,
						"DiscountEndDate":null
					}
					</xsl:for-each>
				</xsl:if>]
		}
	</xsl:for-each>]}
</xsl:for-each>
]
</xsl:template>

<xsl:template name="SpringReplaceQuotation">  
	<xsl:param name="text"/>   
		<xsl:choose>                         
	        <xsl:when test="contains($text, '&quot;')">  
	            <xsl:variable name="nextString">                                      
	                <xsl:call-template name="SpringReplaceQuotation">                                       
	                    <xsl:with-param name="text" select="substring-after($text, '&quot;')"/>                                       
	                </xsl:call-template>                                
	            </xsl:variable>                                
	            <xsl:value-of select="concat(substring-before($text, '&quot;'), '\&quot;', $nextString)"/> 
	        </xsl:when>                         
	        <xsl:otherwise>                                
	            <xsl:value-of select="$text"/>                         
	        </xsl:otherwise>                         
	    </xsl:choose>    
</xsl:template>

<xsl:template name="ConvertDateToUnixtime">
  <xsl:param name="mydate"/>

    <xsl:choose>
  <xsl:when test="$mydate != ''">
    <!-- Extract year, month, day -->
    <xsl:variable name="year" select="substring($mydate, 7, 4)"/>
    <xsl:variable name="month" select="substring($mydate, 4, 2)"/>
    <xsl:variable name="day" select="substring($mydate, 1, 2)"/>

    <!-- Calculate total number of days from 1970-01-01 -->
    <xsl:variable name="daysInYears" select="($year - 1970) * 365 + floor(($year - 1969) div 4)"/>
    <xsl:variable name="daysInMonths">
      <xsl:choose>
        <xsl:when test="$month = '01'">0</xsl:when>
        <xsl:when test="$month = '02'">31</xsl:when>
        <xsl:when test="$month = '03'">59</xsl:when>
        <xsl:when test="$month = '04'">90</xsl:when>
        <xsl:when test="$month = '05'">120</xsl:when>
        <xsl:when test="$month = '06'">151</xsl:when>
        <xsl:when test="$month = '07'">181</xsl:when>
        <xsl:when test="$month = '08'">212</xsl:when>
        <xsl:when test="$month = '09'">243</xsl:when>
        <xsl:when test="$month = '10'">273</xsl:when>
        <xsl:when test="$month = '11'">304</xsl:when>
        <xsl:when test="$month = '12'">334</xsl:when>
      </xsl:choose>
    </xsl:variable>

    <xsl:variable name="leapDay">
      <xsl:choose>
        <xsl:when test="$month > 2 and ($year mod 4 = 0) and not(($year mod 100 = 0) and ($year mod 400 != 0))">1</xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>

    <xsl:variable name="totalDays" select="$daysInYears + $daysInMonths + $leapDay + number($day) - 1"/>
    <xsl:variable name="timestamp" select="$totalDays * 86400"/>

    <!-- Output the result -->
    <xsl:value-of select="concat($timestamp, '000')"/>
  </xsl:when>
  <xsl:otherwise>
    <xsl:text>null</xsl:text>
  </xsl:otherwise>
</xsl:choose>


</xsl:template>

<xsl:template name="ConvertNumber">
  <xsl:param name="mynumber"/>
  <xsl:choose>
		<xsl:when test="$mynumber != ''">
			<xsl:variable name="withoutdots" select="translate($mynumber, '. ', '')"/>
			<xsl:value-of select="translate($withoutdots, ', ', '. ')"/>
		</xsl:when>
		<xsl:otherwise>null</xsl:otherwise>
	</xsl:choose>
</xsl:template>

<xsl:template name="ConvertPercent">
  <xsl:param name="mypercent"/>
  <xsl:choose>
		<xsl:when test="$mypercent != ''">
			<xsl:variable name="withoutdots" select="translate($mypercent, '. ', '')"/>
			<xsl:variable name="withoutcommas" select="translate($withoutdots, ', ', '')"/>0.<xsl:value-of select="substring-before($withoutcommas, '%')"/>
		</xsl:when>
		<xsl:otherwise>null</xsl:otherwise>
	</xsl:choose>
</xsl:template>

<xsl:template name="YNTax">
  <xsl:param name="taxperc"/>
	<xsl:choose>
		<xsl:when test="$taxperc = '19%'">"Y"</xsl:when>
		<xsl:when test="$taxperc = '16%'">"Y"</xsl:when>
		<xsl:otherwise>"N"</xsl:otherwise>
	</xsl:choose>
</xsl:template>

<xsl:template name="ConvertMSISDN">
  <xsl:param name="msisdn"/>
  <xsl:choose>
		<xsl:when test="$msisdn != ''">
			<xsl:choose>
				<xsl:when test="substring($msisdn,1,1) = 0">"49<xsl:value-of select="translate(normalize-space(substring-after($msisdn, '0')), ' ','')"/>"</xsl:when>
				<xsl:otherwise>"<xsl:value-of select="translate(normalize-space($msisdn), ' ','')"/>"</xsl:otherwise>
			</xsl:choose>
		</xsl:when>
		<xsl:otherwise>null</xsl:otherwise>
	</xsl:choose>
</xsl:template>

<xsl:template name="Null">
  <xsl:param name="v"/>
  <xsl:choose>
		<xsl:when test="$v != ''">"<xsl:value-of select="$v"/>"</xsl:when>
		<xsl:otherwise>null</xsl:otherwise>
	</xsl:choose>
</xsl:template>
</xsl:stylesheet>

// Private audit harness; links unmodified InputParameter.o. Does not run a model.
#include <iostream>
#include <cassert>
#include "global.h"
InputParameter *inputParameter;Technology *tech,*devtech,*gtech;MemCell *cell;Wire *localWire,*globalWire;MemCell **sweepCells;
int main(int argc,char**argv){
 assert(argc==2);InputParameter x;x.ReadInputParameterFromFile(argv[1]);
 assert(x.designTarget==RAM_chip && x.processNode==3 && x.capacity==67108864 && x.wordWidth==16384);
 assert(x.optimizationTarget==read_latency_optimized && x.temperature==300 && x.associativity==16 && x.deviceRoadmap==LOP);
 assert(x.cacheAccessMode==normal_access_mode && x.routingMode==h_tree && x.internalSensing && x.isPruningEnabled);
 assert(x.minLocalWireType==local_aggressive && x.maxLocalWireType==local_aggressive && x.minGlobalWireType==global_aggressive && x.maxGlobalWireType==global_aggressive);
 assert(x.minLocalWireRepeaterType==repeated_opt && x.maxLocalWireRepeaterType==repeated_opt && x.minGlobalWireRepeaterType==repeated_opt && x.maxGlobalWireRepeaterType==repeated_opt);
 assert(!x.minIsLocalWireLowSwing && !x.maxIsLocalWireLowSwing && !x.minIsGlobalWireLowSwing && !x.maxIsGlobalWireLowSwing);
 assert(x.minNumRowSubArray==1 && x.maxNumRowSubArray==512 && x.minNumColumnSubArray==1 && x.maxNumColumnSubArray==512);
 assert(x.minAreaOptimizationLevel==latency_first && x.maxAreaOptimizationLevel==latency_first);
 assert(x.minStackLayer==1 && x.maxStackLayer==1 && x.partitionGranularity==0 && x.localTsvProjection==0 && x.globalTsvProjection==0 && x.tsvRedundancy==1.0);
 assert(!x.quantize && x.fileMemCell.size()==1 && x.fileMemCell[0]=="config/New_Configs/SRAM_cell_3nm.cell");
 std::cout<<"{\"all_supported_options_asserted\":true,\"design_target\":\"RAM\",\"process_node_nm\":"<<x.processNode<<",\"capacity_bytes\":"<<x.capacity<<",\"wordwidth_bits\":"<<x.wordWidth<<",\"input_associativity_before_applyConstraint\":"<<x.associativity<<",\"unforced_bank_rows_min_max\":["<<x.minNumRowSubArray<<","<<x.maxNumRowSubArray<<"],\"unforced_bank_columns_min_max\":["<<x.minNumColumnSubArray<<","<<x.maxNumColumnSubArray<<"],\"quantize\":false,\"NSWiring\":\"unsupported; no field or handler\"}\n";
}

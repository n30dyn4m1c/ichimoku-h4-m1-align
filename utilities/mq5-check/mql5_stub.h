// Minimal C++ stand-in for the part of the MQL5 API the bottom-up stack EAs use.
// Only for mq5check.py: it lets g++ parse and type-check an .mq5 file. Nothing here runs.
#pragma once
#include <string>
#include <vector>

typedef std::string string;
typedef long long datetime;
// ulong and uint come from <sys/types.h>

enum ENUM_TIMEFRAMES { PERIOD_M1, PERIOD_M2, PERIOD_M5, PERIOD_M15, PERIOD_M30, PERIOD_H1, PERIOD_H4, PERIOD_D1,
                       PERIOD_W1, PERIOD_MN1 };
enum { INIT_SUCCEEDED = 0, INIT_FAILED = 1, INVALID_HANDLE = -1 };
enum ENUM_SYM_D { SYMBOL_BID, SYMBOL_ASK, SYMBOL_POINT, SYMBOL_TRADE_TICK_VALUE, SYMBOL_TRADE_TICK_SIZE,
                  SYMBOL_VOLUME_STEP, SYMBOL_VOLUME_MIN, SYMBOL_VOLUME_MAX };
enum ENUM_DAY_OF_WEEK { SUNDAY = 0, MONDAY = 1, TUESDAY = 2, WEDNESDAY = 3, THURSDAY = 4, FRIDAY = 5, SATURDAY = 6 };
enum ENUM_SYM_I { SYMBOL_SPREAD, SYMBOL_TRADE_STOPS_LEVEL, SYMBOL_DIGITS, SYMBOL_TRADE_MODE };
enum { SYMBOL_TRADE_MODE_DISABLED = 0, SYMBOL_TRADE_MODE_LONGONLY = 1, SYMBOL_TRADE_MODE_SHORTONLY = 2,
       SYMBOL_TRADE_MODE_CLOSEONLY = 3, SYMBOL_TRADE_MODE_FULL = 4 };
enum ENUM_ACC_D { ACCOUNT_EQUITY, ACCOUNT_MARGIN_FREE, ACCOUNT_BALANCE };
enum ENUM_ACC_I { ACCOUNT_TRADE_ALLOWED, ACCOUNT_MARGIN_MODE };
enum { ACCOUNT_MARGIN_MODE_RETAIL_NETTING = 0, ACCOUNT_MARGIN_MODE_EXCHANGE = 1, ACCOUNT_MARGIN_MODE_RETAIL_HEDGING = 2 };
enum ENUM_TERM_I { TERMINAL_CONNECTED, TERMINAL_TRADE_ALLOWED };
enum { TRADE_RETCODE_DONE = 10009, TRADE_RETCODE_DONE_PARTIAL = 10010 };
enum ENUM_POS_S { POSITION_SYMBOL, POSITION_COMMENT };
enum ENUM_POS_I { POSITION_MAGIC, POSITION_TYPE, POSITION_TIME, POSITION_IDENTIFIER };
enum ENUM_POS_D { POSITION_SL, POSITION_TP, POSITION_PRICE_OPEN, POSITION_PRICE_CURRENT, POSITION_VOLUME };
enum { POSITION_TYPE_BUY, POSITION_TYPE_SELL };
enum ENUM_ORDER_TYPE { ORDER_TYPE_BUY, ORDER_TYPE_SELL };
enum ENUM_DEAL_I { DEAL_MAGIC, DEAL_ENTRY, DEAL_TIME, DEAL_REASON, DEAL_POSITION_ID, DEAL_TYPE };
enum ENUM_DEAL_S { DEAL_SYMBOL, DEAL_COMMENT };
enum { DEAL_TYPE_BUY = 0, DEAL_TYPE_SELL = 1, DEAL_TYPE_BALANCE = 2 };
enum ENUM_DEAL_D { DEAL_PROFIT, DEAL_SWAP, DEAL_COMMISSION, DEAL_PRICE, DEAL_VOLUME, DEAL_FEE };
enum { DEAL_ENTRY_IN, DEAL_ENTRY_OUT, DEAL_ENTRY_INOUT, DEAL_ENTRY_OUT_BY };
enum { DEAL_REASON_CLIENT, DEAL_REASON_EXPERT, DEAL_REASON_SL, DEAL_REASON_TP, DEAL_REASON_SO, DEAL_REASON_MOBILE, DEAL_REASON_WEB };
const double EMPTY_VALUE = 1.7976931348623157e308;

struct MqlRates { datetime time; double open, high, low, close; long tick_volume; int spread; long real_volume; };
struct MqlDateTime { int year, mon, day, hour, min, sec, day_of_week, day_of_year; };

// MQL5 dynamic array ("MqlRates r[];")
template <class T> struct DynArr { std::vector<T> v; T &operator[](int i) { return v[i]; } };

template <class A> int CopyRates(string, ENUM_TIMEFRAMES, datetime, datetime, A &);
template <class A> int CopyBuffer(int, int, int, int, A &);
inline int BarsCalculated(int){return 0;}
inline ulong GetTickCount64(){return 0;}
template <class A> bool ArraySetAsSeries(A &, bool);
template <class A> int ArraySize(A &);
int iIchimoku(string, ENUM_TIMEFRAMES, int, int, int);
int iATR(string, ENUM_TIMEFRAMES, int);
int iADX(string, ENUM_TIMEFRAMES, int);
datetime iTime(string, ENUM_TIMEFRAMES, int);
double iClose(string, ENUM_TIMEFRAMES, int);
double iHigh(string, ENUM_TIMEFRAMES, int);
double iLow(string, ENUM_TIMEFRAMES, int);
int iBarShift(string, ENUM_TIMEFRAMES, datetime, bool = false);
int PeriodSeconds(ENUM_TIMEFRAMES);
datetime StructToTime(MqlDateTime &);
bool IndicatorRelease(int);
bool SymbolSelect(string, bool);
double SymbolInfoDouble(string, ENUM_SYM_D);
long SymbolInfoInteger(string, ENUM_SYM_I);
bool SymbolInfoSessionTrade(string, ENUM_DAY_OF_WEEK, uint, datetime &, datetime &);
double AccountInfoDouble(ENUM_ACC_D);
long AccountInfoInteger(ENUM_ACC_I);
int TerminalInfoInteger(ENUM_TERM_I);
int PositionsTotal();
ulong PositionGetTicket(int);
bool PositionSelectByTicket(ulong);
string PositionGetString(ENUM_POS_S);
long PositionGetInteger(ENUM_POS_I);
double PositionGetDouble(ENUM_POS_D);
bool OrderCalcMargin(ENUM_ORDER_TYPE, string, double, double, double &);
bool HistorySelect(datetime, datetime);
bool HistorySelectByPosition(long);
int HistoryDealsTotal();
ulong HistoryDealGetTicket(int);
long HistoryDealGetInteger(ulong, ENUM_DEAL_I);
double HistoryDealGetDouble(ulong, ENUM_DEAL_D);
string HistoryDealGetString(ulong, ENUM_DEAL_S);
bool GlobalVariableCheck(string);
double GlobalVariableGet(string);
datetime GlobalVariableSet(string, double);
bool GlobalVariableDel(string);
void GlobalVariablesFlush();
datetime TimeCurrent();
datetime TimeLocal();
datetime TimeGMT();
template <class T> void ZeroMemory(T &);
bool TimeToStruct(datetime, MqlDateTime &);
double NormalizeDouble(double, int);
double MathMax(double, double);
double MathMin(double, double);
double MathFloor(double);
double MathAbs(double);
double MathCeil(double);
double MathRound(double);
double MathPow(double, double);
bool MathIsValidNumber(double);
string IntegerToString(long);
string DoubleToString(double, int = 8);
double StringToDouble(string);
string StringFormat(string, ...);
int StringLen(string);
int StringSplit(string, char, DynArr<string> &);
int StringTrimLeft(string &);
int StringTrimRight(string &);
template <class... A> void Print(A...);
bool SendNotification(string);
template <class... A> void Alert(A...);

class CTrade
{
public:
   void SetDeviationInPoints(ulong);
   void SetExpertMagicNumber(ulong);
   bool SetTypeFillingBySymbol(string);
   bool Buy(double, string, double, double, double, string);
   bool Sell(double, string, double, double, double, string);
   bool PositionClose(ulong);
   bool PositionModify(ulong, double, double);
   uint ResultRetcode();
   double ResultPrice();
};

// Telegram copy of alerts (VPS build, 2026-12-02)
typedef unsigned char uchar;
enum { WHOLE_ARRAY = -1, CP_UTF8 = 65001 };
enum ENUM_MQL_INFO_INTEGER { MQL_TESTER, MQL_OPTIMIZATION, MQL_TRADE_ALLOWED };
int MQLInfoInteger(ENUM_MQL_INFO_INTEGER);
template <class A> int StringToCharArray(string, A &, int = 0, int = -1, int = 0);
template <class A> string CharArrayToString(A &, int = 0, int = -1, int = 0);
string CharToString(uchar);
void ResetLastError();
int GetLastError();
void Sleep(int);
template <class A, class B> int WebRequest(string, string, string, int, A &, B &, string &);

// Telegram file fallback (VPS build, 2026-12-08)
enum { FILE_READ = 1, FILE_WRITE = 2, FILE_TXT = 16, FILE_ANSI = 32, FILE_SHARE_READ = 128 };
int FileOpen(string, int, short = '\t', uint = 0);
void FileClose(int);
bool FileIsEnding(int);
string FileReadString(int, int = -1);
uint FileWriteString(int, string, int = -1);
int StringFind(string, string, int = 0);
ushort StringGetCharacter(string, int);
string StringSubstr(string, int, int = -1);
bool StringToLower(string &);
